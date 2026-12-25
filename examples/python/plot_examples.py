"""Reproduce the book's figures from the runnable Python examples."""

import argparse
import contextlib
import io
import runpy
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from linear_regression import HOLDOUT, TRAIN, training_history


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
plt.rcParams.update(
    {
        "font.size": 11,
        "svg.fonttype": "none",
        "svg.hashsalt": "optimization-manual",
        "axes.spines.top": False,
        "axes.spines.right": False,
    }
)


def run_example(name):
    with contextlib.redirect_stdout(io.StringIO()):
        return runpy.run_path(str(HERE / f"{name}.py"))


def save(fig, output, name):
    fig.savefig(output / f"{name}.svg", bbox_inches="tight", metadata={"Date": None})
    plt.close(fig)


def plot_pareto(output):
    nsga = run_example("multiobjective_nsga2")["result"]
    with contextlib.redirect_stdout(io.StringIO()) as text:
        runpy.run_path(str(HERE / "multiobjective_epsilon.py"))
    exact = [dict(field.split("=") for field in line.split()) for line in text.getvalue().splitlines()]
    fig, ax = plt.subplots(figsize=(7, 4.5), layout="constrained")
    ax.plot([2, 10], [10, 2], color="#1655a3", label="Analytical Pareto front")
    ax.scatter(nsga.F[:, 0], nsga.F[:, 1], marker="x", s=32, color="#a34a08", label="NSGA-II (seed 7)")
    ax.scatter(
        [float(row["cost"]) for row in exact],
        [float(row["emissions"]) for row in exact],
        s=95, facecolors="none", edgecolors="#145d3d", linewidths=2,
        label="Exact cap solves",
    )
    ax.set(xlabel="Cost", ylabel="Emissions", xlim=(1, 11), ylim=(1, 11), title="Cost and emissions trade-off")
    ax.set_aspect("equal")
    ax.grid(alpha=0.25)
    ax.legend(loc="upper right", fontsize=9)
    save(fig, output, "energy-pareto")


def plot_schedule(output):
    example = run_example("heuristic_schedule")
    durations, assignment = example["DURATIONS"], example["assignment"]
    fig, ax = plt.subplots(figsize=(8, 3.2), layout="constrained")
    starts = [0, 0]
    colors = ("#d5e6f5", "#f7dfb4", "#cbe9d8", "#ead2ea", "#d8dfe6")
    for job, (duration, bit) in enumerate(zip(durations, assignment)):
        machine = 0 if bit else 1
        ax.barh(machine, duration, left=starts[machine], height=0.48,
                color=colors[job], edgecolor="#253746", linewidth=1.2)
        ax.text(starts[machine] + duration / 2, machine, f"Job {job + 1}\n{duration} units",
                ha="center", va="center", fontsize=10)
        starts[machine] += duration
    makespan = max(starts)
    ax.axvline(makespan, color="#a34a08", linestyle="--", linewidth=2, label=f"Makespan: {makespan}")
    ax.set(yticks=[0, 1], yticklabels=["Machine A", "Machine B"], xlabel="Time units",
           title="Genetic algorithm schedule (seed 7)", xlim=(0, makespan + 5))
    ax.invert_yaxis()
    ax.legend(loc="center right")
    save(fig, output, "schedule-gantt")


def plot_distribution(output):
    example = run_example("distribution_case")
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), layout="constrained")
    warehouse_y = (2.35, 0.65)
    store_y = (2.8, 1.5, 0.2)
    for ax, (name, capacities) in zip(axes, (("normal", (8, 7)), ("disrupted", (7, 7)))):
        with contextlib.redirect_stdout(io.StringIO()) as text:
            example["solve_case"](name, capacities)
        rows = [dict(field.split("=") for field in line.split()) for line in text.getvalue().splitlines()]
        total = next(float(row["total_cost"]) for row in rows if "total_cost" in row)
        routes = [row for row in rows if "shipment" in row and float(row["shipment"]) > 1e-8]
        shortages = {row["store"]: float(row["shortage"]) for row in rows if "shortage" in row}
        for row in routes:
            i = example["WAREHOUSES"].index(row["warehouse"])
            j = example["STORES"].index(row["store"])
            ax.annotate("", xy=(3.15, store_y[j]), xytext=(0.85, warehouse_y[i]),
                        arrowprops={"arrowstyle": "->", "color": "#245b90", "lw": 1.8})
            ax.text(2.0, (warehouse_y[i] + store_y[j]) / 2,
                    f'{float(row["shipment"]):g} t @ {example["COST"][i][j]:g}',
                    ha="center", va="center", fontsize=10,
                    bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.2})
        for i, warehouse in enumerate(example["WAREHOUSES"]):
            ax.text(0.35, warehouse_y[i], f"{warehouse}\ncap. {capacities[i]} t", ha="center", va="center",
                    bbox={"boxstyle": "round,pad=0.35", "facecolor": "#e4f0fa", "edgecolor": "#245b90"})
        for j, store in enumerate(example["STORES"]):
            shortage = shortages[store]
            label = f"{store.title()}\ndemand {example['DEMAND'][j]:g} t"
            if shortage > 1e-8:
                label += f"\nshortage {shortage:g} t"
            ax.text(3.65, store_y[j], label, ha="center", va="center",
                    bbox={"boxstyle": "round,pad=0.35", "facecolor": "#fff0df" if shortage else "#e4f2e8",
                          "edgecolor": "#a34a08" if shortage else "#2b6f4a"})
        ax.set(xlim=(-0.3, 4.4), ylim=(-0.65, 3.5), title=f"{name.title()}: total cost {total:g}")
        ax.axis("off")
    fig.suptitle("Optimal shipment plans: tonnes @ cost per tonne, positive routes only", fontsize=14)
    save(fig, output, "distribution-networks")


def plot_regression(output):
    history = training_history()
    weight, bias, _ = history[-1]
    fig, (fit, loss) = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    fit.scatter(*zip(*TRAIN), color="#1655a3", label="Training points")
    fit.scatter(*zip(*HOLDOUT), color="#a34a08", marker="x", s=70, label="Holdout")
    x = np.linspace(-2.5, 3.4, 100)
    fit.plot(x, weight * x + bias, color="#2b6f4a", label="Fitted line")
    fit.set(xlabel="x", ylabel="y", title="Fit after 100 updates")
    fit.legend(fontsize=9)
    loss.semilogy(range(len(history)), [row[2] for row in history], color="#1655a3")
    loss.set(xlabel="Gradient updates", ylabel="Training mean squared error (log scale)",
             title="Training loss")
    for ax in (fit, loss):
        ax.grid(alpha=0.25)
    save(fig, output, "regression-training")


def plot_objective(output):
    example = run_example("resource_allocation")
    value = example["value"]
    optimum = (value(example["model"].x), value(example["model"].y))
    fig, ax = plt.subplots(figsize=(6, 5), layout="constrained")
    ax.fill([0, 5, 4, 0], [0, 0, 2, 4], color="#d9eae1", label="Feasible region")
    x = np.linspace(0, 5.5, 200)
    ax.plot(x, 10 - 2 * x, color="#596877", label="Labor boundary")
    ax.plot(x, (8 - x) / 2, color="#596877", linestyle="--", label="Material boundary")
    for profit, style in ((8, ":"), (12, "--"), (16, "-")):
        ax.plot(x, (profit - 3 * x) / 2, linestyle=style, color="#1655a3", label=f"Profit = {profit}")
    ax.scatter(*optimum, color="#a34a08", zorder=5, label=f"Optimum ({optimum[0]:g}, {optimum[1]:g})")
    ax.annotate("", xy=(3.45, 1.75), xytext=(2.55, 1.15),
                arrowprops={"arrowstyle": "->", "color": "#a34a08", "lw": 1.8})
    ax.text(2.45, 0.85, "Increasing profit", color="#873b04", fontsize=10)
    ax.set(xlim=(0, 5.7), ylim=(0, 5), xlabel="Product A (x)", ylabel="Product B (y)",
           title="Moving the objective line")
    ax.grid(alpha=0.2)
    ax.legend(loc="upper right", fontsize=8)
    save(fig, output, "linear-objective-lines")


BLUE, ORANGE, GREEN, GREY, FILL = "#1655a3", "#a34a08", "#2b6f4a", "#596877", "#d9eae1"


def plot_convexity(output):
    fig, axes = plt.subplots(1, 4, figsize=(13, 3.4), layout="constrained")
    convex_set, nonconvex_set, convex_fn, nonconvex_fn = axes

    angle = np.linspace(0, 2 * np.pi, 200)
    convex_set.fill(1.6 * np.cos(angle), np.sin(angle), color=FILL, edgecolor=GREEN, lw=2)
    convex_set.plot([-1.1, 1.0], [-0.4, 0.55], "-o", color=BLUE, lw=2)
    convex_set.set_title("Convex set")

    nonconvex_set.fill([0, 3, 3, 1, 1, 0], [0, 0, 1, 1, 3, 3], color=FILL, edgecolor=GREEN, lw=2)
    nonconvex_set.plot([2.5, 0.5], [0.5, 2.5], "o", color=BLUE)
    nonconvex_set.plot([2.5, 1.5], [0.5, 1.5], color=BLUE, lw=2)
    nonconvex_set.plot([1.5, 0.5], [1.5, 2.5], color=ORANGE, lw=2, linestyle="--")
    nonconvex_set.text(1.65, 1.75, "leaves\nthe set", color="#873b04", fontsize=9)
    nonconvex_set.set_title("Nonconvex set")

    x = np.linspace(-1.6, 1.6, 200)
    convex_fn.plot(x, x**2, color=GREEN, lw=2)
    convex_fn.plot([-1.4, 1.0], [1.96, 1.0], "-o", color=BLUE, lw=2)
    convex_fn.text(-0.55, 1.95, "chord above\nthe graph", color=BLUE, fontsize=9)
    convex_fn.set_title("Convex function")

    f = (x**2 - 1) ** 2 + 0.1 * x
    nonconvex_fn.plot(x, f, color=GREEN, lw=2)
    ends = np.array([-1.0, 1.0])
    nonconvex_fn.plot(ends, (ends**2 - 1) ** 2 + 0.1 * ends, "-o", color=ORANGE, lw=2)
    nonconvex_fn.text(-0.55, 0.3, "chord below\nthe graph", color="#873b04", fontsize=9)
    nonconvex_fn.set_title("Nonconvex function")

    for ax in (convex_set, nonconvex_set):
        ax.set_aspect("equal", adjustable="datalim")
    for ax in axes:
        ax.axis("off")
    save(fig, output, "convexity")


def plot_lp_outcomes(output):
    fig, (region, infeasible, unbounded) = plt.subplots(1, 3, figsize=(12, 3.8), layout="constrained")
    region.fill([0, 5, 0], [0, 0, 10], color=FILL)
    x = np.linspace(0, 6.5, 50)
    region.plot(x, 10 - 2 * x, color=GREY, lw=2, label="2x + y = 10")
    region.annotate("", xy=(4.6, 3.6), xytext=(3.6, 3.1),
                    arrowprops={"arrowstyle": "->", "color": ORANGE, "lw": 1.8})
    region.text(4.0, 4.0, "violates\nthe limit", color="#873b04", fontsize=9)
    region.text(0.6, 2.5, "2x + y ≤ 10\nx, y ≥ 0", color="#24513a")
    region.set(xlim=(-0.5, 6.5), ylim=(-0.5, 11), title="Feasible region")

    infeasible.axvspan(-1, 1, color="#d5e6f5")
    infeasible.axvspan(2, 4, color="#fff0df")
    infeasible.axvline(1, color=BLUE, lw=2)
    infeasible.axvline(2, color=ORANGE, lw=2)
    infeasible.text(-0.85, 3.3, "x ≤ 1", color=BLUE)
    infeasible.text(2.6, 3.3, "x ≥ 2", color="#873b04")
    infeasible.text(1.5, 1.6, "no point\nsatisfies\nboth", ha="center", fontsize=9)
    infeasible.set(xlim=(-1, 4), ylim=(0, 4), title="Infeasible")

    unbounded.axvspan(0, 6, color=FILL)
    unbounded.axvline(0, color=GREY, lw=2)
    for level in (1, 2.5, 4):
        unbounded.axvline(level, color=BLUE, lw=1.2, linestyle="--")
    unbounded.annotate("", xy=(5.8, 2), xytext=(4.2, 2),
                       arrowprops={"arrowstyle": "->", "color": ORANGE, "lw": 2})
    unbounded.text(0.2, 3.3, "maximize x\nsubject to x ≥ 0", color="#24513a",
                   bbox={"facecolor": FILL, "edgecolor": "none", "pad": 2})
    unbounded.text(4.2, 1.3, "keeps\nimproving", color="#873b04", fontsize=9)
    unbounded.set(xlim=(-1, 6), ylim=(0, 4), title="Unbounded")

    for ax in (region, infeasible, unbounded):
        ax.set(xlabel="x", ylabel="y")
        ax.grid(alpha=0.2)
    save(fig, output, "lp-outcomes")


def plot_quadratic_kkt(output):
    fig, ax = plt.subplots(figsize=(6.4, 4.6), layout="constrained")
    ax.fill([0, 3, 0], [0, 0, 3], color=FILL, label="Feasible region")
    grid_x, grid_y = np.meshgrid(np.linspace(-0.4, 4.4, 300), np.linspace(-0.6, 3.0, 300))
    levels = ax.contour(grid_x, grid_y, (grid_x - 3) ** 2 + (grid_y - 1) ** 2,
                        levels=(0.5, 1, 2, 3), colors=GREY, linewidths=1, linestyles=":")
    ax.clabel(levels, fmt="%g", fontsize=8)
    x = np.linspace(-0.4, 3.4, 50)
    ax.plot(x, 3 - x, color=GREY, lw=2, label="x + y = 3")
    ax.scatter([3], [1], marker="*", s=180, color=GREEN, zorder=5, label="Target (3, 1)")
    ax.scatter([2.5], [0.5], color=ORANGE, s=60, zorder=5, label="Optimum (2.5, 0.5)")
    scale = 0.7
    ax.annotate("", xy=(2.5 - scale, 0.5 - scale), xytext=(2.5, 0.5),
                arrowprops={"arrowstyle": "->", "color": BLUE, "lw": 2})
    ax.annotate("", xy=(2.5 + scale, 0.5 + scale), xytext=(2.5, 0.5),
                arrowprops={"arrowstyle": "->", "color": ORANGE, "lw": 2})
    ax.text(1.0, -0.35, "∇f = (−1, −1)", color=BLUE)
    ax.text(3.0, 1.35, "λ∇g = (1, 1)", color="#873b04")
    ax.set(xlim=(-0.4, 4.4), ylim=(-0.6, 3.0), xlabel="x", ylabel="y",
           title="Stationarity at the capacity-constrained optimum")
    ax.set_aspect("equal")
    ax.grid(alpha=0.2)
    ax.legend(loc="upper right", fontsize=8)
    save(fig, output, "quadratic-kkt")


def plot_nonconvex_paths(output):
    from scipy.optimize import minimize

    example = run_example("nonconvex_starts")
    objective, gradient = example["objective"], example["gradient"]
    x = np.linspace(-1.6, 1.6, 300)
    fig, ax = plt.subplots(figsize=(7, 4), layout="constrained")
    ax.plot(x, [objective([value]) for value in x], color=GREY, lw=2)
    for start, color in ((-1.5, BLUE), (1.5, ORANGE)):
        iterates = [start]
        result = minimize(objective, [start], jac=gradient, method="BFGS",
                          callback=lambda xk: iterates.append(float(xk[0])))
        assert result.success
        values = [objective([value]) for value in iterates]
        ax.plot(iterates, values, "-o", color=color, ms=5, lw=1.2,
                label=f"Start {start:g}: {len(iterates) - 1} iterations, x ≈ {iterates[-1]:.3f}")
    ax.set(xlabel="x", ylabel="f(x)", title="SciPy BFGS iterates from two starting points", ylim=(-0.4, 1.9))
    ax.grid(alpha=0.2)
    ax.legend(loc="upper center", fontsize=9)
    save(fig, output, "nonconvex-paths")


def plot_integer_lattice(output):
    fig, (setup, rounding) = plt.subplots(1, 2, figsize=(11, 4.6), layout="constrained")
    points = [(x, y) for x in range(7) for y in range(6)]

    setup.fill([0, 5, 4, 0], [0, 0, 2, 4], color=FILL, label="LP region (labor, material)")
    feasible = [(x, y) for x, y in points if 2 * x + y <= 10 and x + 2 * y <= 8]
    branch0 = [(x, y) for x, y in feasible if y == 0]
    branch1 = [(x, y) for x, y in feasible if y > 0]
    best0 = max(branch0, key=lambda p: 3 * p[0] + 2 * p[1])
    best1 = max(feasible, key=lambda p: 3 * p[0] + 2 * p[1] - 1.5)
    assert best0 == (5, 0) and best1 == (4, 2)
    setup.scatter(*zip(*[p for p in points if p not in feasible]), color="#c4ccd4", s=14)
    setup.scatter(*zip(*branch1), color=BLUE, s=28, label="Needs setup (z = 1)")
    setup.scatter(*zip(*branch0), color=GREEN, s=28, label="No setup (z = 0)")
    setup.scatter(*best0, marker="*", s=260, color=GREEN, edgecolor="white", zorder=5)
    setup.scatter(*best1, marker="*", s=260, color=BLUE, edgecolor="white", zorder=5)
    setup.annotate("z = 0 best: profit 15", xy=best0, xytext=(5.2, 0.55), fontsize=9, color="#24513a",
                   arrowprops={"arrowstyle": "-", "color": GREEN})
    setup.annotate("z = 1 best: 16 − 1.5 = 14.5", xy=best1, xytext=(3.2, 3.2), fontsize=9, color=BLUE,
                   arrowprops={"arrowstyle": "-", "color": BLUE})
    setup.set(title="Integer plans in the two setup branches")
    setup.legend(loc="upper right", fontsize=8)

    rounding.fill([0, 5, 10 / 3, 0], [0, 0, 10 / 3, 5], color=FILL, label="LP region, material 10")
    feasible10 = [(x, y) for x, y in points if 2 * x + y <= 10 and x + 2 * y <= 10]
    best = max(feasible10, key=lambda p: 3 * p[0] + 2 * p[1])
    assert best == (4, 2)
    rounding.scatter(*zip(*[p for p in points if p not in feasible10]), color="#c4ccd4", s=14)
    rounding.scatter(*zip(*feasible10), color=BLUE, s=28, label="Integer feasible")
    rounding.scatter([10 / 3], [10 / 3], color=ORANGE, s=70, zorder=5)
    rounding.annotate("LP optimum (10/3, 10/3),\nprofit 50/3", xy=(10 / 3, 10 / 3), xytext=(4.4, 2.95),
                      fontsize=9, color="#873b04", arrowprops={"arrowstyle": "-", "color": ORANGE},
                      bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.85, "pad": 1})
    rounding.scatter([4], [4], marker="x", s=90, color=ORANGE, zorder=5)
    rounding.text(4.25, 4.15, "rounded up (4, 4):\ninfeasible", fontsize=9, color="#873b04")
    rounding.annotate("rounded down (3, 3): profit 15", xy=(3, 3), xytext=(0.3, 4.3), fontsize=9,
                      arrowprops={"arrowstyle": "-", "color": GREY})
    rounding.scatter(*best, marker="*", s=260, color=GREEN, edgecolor="white", zorder=5)
    rounding.annotate("Integer optimum (4, 2):\nprofit 16", xy=best, xytext=(4.4, 1.75), fontsize=9,
                      color="#24513a", arrowprops={"arrowstyle": "-", "color": GREEN},
                      bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.85, "pad": 1})
    rounding.set(title="Rounding the LP optimum")
    rounding.legend(loc="lower right", fontsize=8)

    for ax in (setup, rounding):
        ax.set(xlim=(-0.4, 6.9), ylim=(-0.4, 5.4), xlabel="Units of A (x)", ylabel="Units of B (y)")
        ax.set_aspect("equal")
        ax.grid(alpha=0.2)
    save(fig, output, "integer-lattice")


def plot_two_stage(output):
    example = run_example("uncertain_demand")
    demand = example["DEMAND"]
    quantities = np.arange(0, 17, 2.0)
    costs = np.array([example["solve_plan"](demand, fixed_production=q)["cost"] for q in quantities])
    recourse = costs - quantities
    fig, (total, cut) = plt.subplots(1, 2, figsize=(11, 4.2), layout="constrained")

    total.plot(quantities, costs, "-", color=BLUE, lw=2, label="Expected total cost C(q)")
    plans = (("Scenario-based", example["stochastic"], GREEN),
             ("Mean-demand", example["mean_evaluated"], ORANGE))
    for name, plan, color in plans:
        total.scatter(plan["quantity"], plan["cost"], color=color, s=70, zorder=5,
                      label=f"{name}: q = {plan['quantity']:g}, cost {plan['cost']:g}")
    for kink in demand:
        total.axvline(kink, color=GREY, lw=1, linestyle=":")
    total.set(xlabel="Production q", ylabel="Expected cost", title="Expected cost of each first-stage decision",
              ylim=(0, 30))
    total.legend(loc="upper center", fontsize=8)

    cut.plot(quantities, recourse, color=BLUE, lw=2, label="Expected recourse cost")
    q = np.linspace(0, 16, 50)
    cut.plot(q, 9 - q / 4, color=ORANGE, lw=2, linestyle="--", label="Cut θ ≥ 9 − q/4")
    cut.axhline(0, color=GREY, lw=1.5, linestyle=":", label="Initial bound θ ≥ 0")
    cut.scatter([4], [8], color=ORANGE, s=60, zorder=5)
    cut.text(4.4, 8.6, "touches at q = 4", color="#873b04", fontsize=9)
    cut.set(xlabel="Production q", ylabel="θ", title="Benders optimality cut", ylim=(-1, 26))
    cut.legend(loc="upper right", fontsize=8)

    for ax in (total, cut):
        ax.grid(alpha=0.2)
    save(fig, output, "two-stage-cost")


def plot_weighted_sum(output):
    plans = {"Plan A": (2, 10), "Plan B": (10, 2), "Plan C": (7, 7)}
    for w in np.linspace(0, 1, 101):
        scores = {name: w * c + (1 - w) * e for name, (c, e) in plans.items()}
        assert scores["Plan C"] > min(scores.values())
    fig, ax = plt.subplots(figsize=(6, 4.6), layout="constrained")
    x = np.linspace(1, 11, 50)
    ax.plot(x, 12 - x, color=GREY, lw=1.5, linestyle="--", label="Weighted sum level line, w = 0.5")
    ax.axhline(7, color=GREEN, lw=1.5, linestyle=":", label="Emissions cap 7")
    for name, (c, e) in plans.items():
        color = ORANGE if name == "Plan C" else BLUE
        ax.scatter(c, e, s=80, color=color, zorder=5)
        ax.text(c + 0.3, e + 0.3, name, color=color)
    ax.text(5.2, 8.4, "Pareto-optimal, but never the\nminimum of a weighted sum", fontsize=9, color="#873b04")
    ax.set(xlim=(1, 11), ylim=(1, 11), xlabel="Cost", ylabel="Emissions",
           title="A point that weighted sums miss")
    ax.set_aspect("equal")
    ax.grid(alpha=0.2)
    ax.legend(loc="lower left", fontsize=8)
    save(fig, output, "weighted-sum-gap")


def plot_sdp(output):
    example = run_example("network_sdp")
    x_opt, y_opt = example["x_value"], example["y_value"]
    fig, (graph, curve) = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    nodes = {1: (0, 0), 2: (2, 0), 3: (1, 1.6)}
    for (i, j), weight, label, color in (((1, 2), 1.0, "weight 1", GREY),
                                         ((1, 3), x_opt, f"x = {x_opt:.2f}", BLUE),
                                         ((2, 3), y_opt, f"y = {y_opt:.2f}", BLUE)):
        (x0, y0), (x1, y1) = nodes[i], nodes[j]
        graph.plot([x0, x1], [y0, y1], color=color, lw=1 + 5 * weight, solid_capstyle="round")
        graph.text((x0 + x1) / 2 + (0.12 if i == 2 else -0.12), (y0 + y1) / 2 + (0.05 if i != 1 or j != 2 else -0.25),
                   label, ha="left" if i == 2 else ("right" if j == 3 else "center"), color=color)
    for node, (x, y) in nodes.items():
        graph.scatter(x, y, s=650, color="white", edgecolor="#253746", lw=1.5, zorder=5)
        graph.text(x, y, str(node), ha="center", va="center", zorder=6)
    graph.set(xlim=(-0.8, 2.8), ylim=(-0.6, 2.0), title="Optimal added edge weights")
    graph.set_aspect("equal")
    graph.axis("off")

    shares = np.linspace(0, 1, 101)
    connectivity = []
    for x in shares:
        y = 1 - x
        laplacian = np.array([[1 + x, -1, -x], [-1, 1 + y, -y], [-x, -y, x + y]])
        connectivity.append(np.linalg.eigvalsh(laplacian)[1])
    curve.plot(shares, connectivity, color=BLUE, lw=2, label="λ₂ with x + y = 1")
    curve.scatter([x_opt], [example["connectivity"]], color=ORANGE, s=70, zorder=5,
                  label=f"SDP solution, λ₂ = {example['connectivity']:.2f}")
    curve.set(xlabel="Weight x on edge 1–3 (y = 1 − x)", ylabel="Algebraic connectivity λ₂",
              title="Connectivity along the budget line", ylim=(0.9, 1.6))
    curve.grid(alpha=0.2)
    curve.legend(loc="lower center", fontsize=9)
    save(fig, output, "sdp-connectivity")


def plot_flow_network(output):
    example = run_example("distribution_case")
    fig, ax = plt.subplots(figsize=(9.5, 5.4), layout="constrained")
    source = (0.0, 1.5)
    warehouse_y = (2.35, 0.65)
    store_y = (2.9, 1.5, 0.1)
    arrow = {"arrowstyle": "-|>", "color": "#245b90", "lw": 1.5, "shrinkA": 0, "shrinkB": 2}
    dashed = {**arrow, "color": ORANGE, "linestyle": "--"}
    label_box = {"facecolor": "white", "edgecolor": "none", "pad": 1}
    for i, capacity in enumerate((8, 7)):
        ax.annotate("", xy=(1.6, warehouse_y[i]), xytext=(0.45, source[1]), arrowprops=arrow)
        ax.text(1.0, (source[1] + warehouse_y[i]) / 2 + (0.22 if i == 0 else -0.22),
                f"cap. {capacity}, cost 0", ha="center", va="center", fontsize=9, bbox=label_box)
        for j in range(3):
            start, end = (2.42, warehouse_y[i]), (4.38, store_y[j])
            ax.annotate("", xy=end, xytext=start, arrowprops=arrow)
            t = 0.22
            ax.text(start[0] + t * (end[0] - start[0]), start[1] + t * (end[1] - start[1]),
                    f"{example['COST'][i][j]:g}", ha="center", va="center", fontsize=9, bbox=label_box)
    shortage_arcs = (((0.0, 1.85), -0.42, (2.2, 3.62)), ((0.45, 1.5), 0.0, (0.95, 1.5)),
                     ((0.0, 1.15), 0.42, (2.2, -0.62)))
    for j, (start, rad, label_at) in enumerate(shortage_arcs):
        ax.annotate("", xy=(4.38, store_y[j]), xytext=start,
                    arrowprops={**dashed, "connectionstyle": f"arc3,rad={rad}"})
        ax.text(*label_at, f"shortage, penalty {example['PENALTY'][j]:g}", color="#873b04", fontsize=9,
                ha="center", va="center", bbox=label_box)
    ax.text(*source, "Source\nsupply 15", ha="center", va="center",
            bbox={"boxstyle": "round,pad=0.4", "facecolor": "#f1f3f5", "edgecolor": "#253746"})
    for i, name in enumerate(example["WAREHOUSES"]):
        ax.text(2.0, warehouse_y[i], f"Warehouse {name}", ha="center", va="center",
                bbox={"boxstyle": "round,pad=0.35", "facecolor": "#e4f0fa", "edgecolor": "#245b90"})
    for j, store in enumerate(example["STORES"]):
        ax.text(4.75, store_y[j], f"{store.title()}\ndemand {example['DEMAND'][j]:g}", ha="center",
                va="center", bbox={"boxstyle": "round,pad=0.35", "facecolor": "#e4f2e8", "edgecolor": "#2b6f4a"})
    ax.set(xlim=(-0.5, 5.2), ylim=(-0.85, 3.85), title="Distribution as a minimum-cost flow (normal capacities)")
    ax.axis("off")
    save(fig, output, "distribution-flow")


def plot_schedule_cases(output):
    import itertools

    durations = run_example("heuristic_schedule")["DURATIONS"]

    def finish(bits, offset_b=0):
        a = sum(p for p, bit in zip(durations, bits) if bit)
        return a, offset_b + sum(durations) - a

    delayed = min(itertools.product((1, 0), repeat=len(durations)), key=lambda bits: max(finish(bits, 3)))
    assert max(finish(delayed, 3)) == 17
    cases = (("Baseline", (1, 1, 1, 0, 0), 0), ("Balanced", (1, 1, 0, 0, 0), 0),
             ("Machine B starts at hour 3", delayed, 3))
    colors = ("#d5e6f5", "#f7dfb4", "#cbe9d8", "#ead2ea", "#d8dfe6")
    fig, axes = plt.subplots(3, 1, figsize=(8, 6.4), sharex=True, layout="constrained")
    for ax, (name, bits, offset_b) in zip(axes, cases):
        starts = [0, offset_b]
        if offset_b:
            ax.barh(1, offset_b, color="white", edgecolor=GREY, hatch="//", height=0.48)
            ax.text(offset_b / 2, 1, "maintenance", ha="center", va="center", fontsize=8,
                    bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.5})
        for job, (duration, bit) in enumerate(zip(durations, bits)):
            machine = 0 if bit else 1
            ax.barh(machine, duration, left=starts[machine], height=0.48,
                    color=colors[job], edgecolor="#253746", linewidth=1.2)
            ax.text(starts[machine] + duration / 2, machine, f"{duration} h", ha="center", va="center", fontsize=9)
            starts[machine] += duration
        makespan = max(starts)
        ax.axvline(makespan, color=ORANGE, linestyle="--", linewidth=2)
        ax.set(yticks=[0, 1], yticklabels=["Machine A", "Machine B"], xlim=(0, 23),
               title=f"{name}: makespan {makespan}")
        ax.invert_yaxis()
    axes[-1].set_xlabel("Hours")
    save(fig, output, "schedule-comparison")


def plot_learning_rates(output):
    from linear_regression import loss_and_gradient

    def descend(rate, steps):
        weight, bias = 0.0, 0.0
        path = [(weight, bias, loss_and_gradient(TRAIN, weight, bias)[0])]
        for _ in range(steps):
            _, grad_weight, grad_bias = loss_and_gradient(TRAIN, weight, bias)
            weight, bias = weight - rate * grad_weight, bias - rate * grad_bias
            path.append((weight, bias, loss_and_gradient(TRAIN, weight, bias)[0]))
        return path

    fig, (contours, losses) = plt.subplots(1, 2, figsize=(11, 4.3), layout="constrained")
    w, b = np.meshgrid(np.linspace(-0.6, 3.2, 200), np.linspace(-0.6, 2.4, 200))
    loss = sum((w * x + b - y) ** 2 for x, y in TRAIN) / len(TRAIN)
    contours.contour(w, b, loss, levels=(0.1, 0.5, 1, 2, 4, 8), colors=GREY, linewidths=1)
    path = descend(0.1, 30)
    contours.plot([p[0] for p in path], [p[1] for p in path], "-o", color=BLUE, ms=3, lw=1.2,
                  label="η = 0.1, first 30 steps")
    contours.scatter([2], [1], marker="*", s=200, color=GREEN, zorder=5, label="Minimum (2, 1)")
    contours.set(xlabel="Weight w", ylabel="Bias b", title="Loss contours and descent path")
    contours.legend(loc="upper left", fontsize=8)

    for rate, color, note in ((0.1, BLUE, ""), (0.4, GREEN, ""), (0.55, ORANGE, " (diverges)")):
        history = descend(rate, 30)
        losses.semilogy(range(len(history)), [p[2] for p in history], color=color, lw=2,
                        label=f"η = {rate:g}{note}")
    losses.set(xlabel="Gradient updates", ylabel="Training loss (log scale)",
               title="Effect of the learning rate")
    losses.legend(loc="upper left", fontsize=8)
    for ax in (contours, losses):
        ax.grid(alpha=0.2)
    save(fig, output, "regression-learning-rates")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "assets" / "figures")
    output = parser.parse_args().output_dir
    output.mkdir(parents=True, exist_ok=True)
    plots = (
        plot_pareto, plot_schedule, plot_distribution, plot_regression, plot_objective,
        plot_convexity, plot_lp_outcomes, plot_quadratic_kkt, plot_nonconvex_paths,
        plot_integer_lattice, plot_two_stage, plot_weighted_sum, plot_sdp,
        plot_flow_network, plot_schedule_cases, plot_learning_rates,
    )
    for plot in plots:
        plot(output)
    print(f"Saved {len(plots)} SVG figures to {output}")


if __name__ == "__main__":
    main()
