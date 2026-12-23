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
           title="Genetic algorithm schedule (seed 7)", xlim=(0, makespan + 2))
    ax.invert_yaxis()
    ax.legend(loc="lower right")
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
            ax.text(2.0, (warehouse_y[i] + store_y[j]) / 2, f'{float(row["shipment"]):g} t',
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
    fig.suptitle("Optimal shipment plans: positive routes only", fontsize=14)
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
    ax.annotate("Increasing profit", xy=(3.2, 3.8), xytext=(2.2, 3.13),
                arrowprops={"arrowstyle": "->", "color": "#a34a08"}, color="#873b04")
    ax.set(xlim=(0, 5.7), ylim=(0, 5), xlabel="Product A (x)", ylabel="Product B (y)",
           title="Moving the objective line")
    ax.grid(alpha=0.2)
    ax.legend(loc="upper right", fontsize=8)
    save(fig, output, "linear-objective-lines")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "assets" / "figures")
    output = parser.parse_args().output_dir
    output.mkdir(parents=True, exist_ok=True)
    for plot in (plot_pareto, plot_schedule, plot_distribution, plot_regression, plot_objective):
        plot(output)
    print(f"Saved five SVG figures to {output}")


if __name__ == "__main__":
    main()
