# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "marimo",
#     "numpy>=1.23.5,<3",
#     "pyomo>=6.8,<7",
#     "highspy>=1.9,<2",
#     "pymoo>=0.6.1,<0.7",
# ]
# ///
import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import numpy as np
    from pyomo.environ import (
        Binary,
        ConcreteModel,
        Constraint,
        NonNegativeReals,
        Objective,
        RangeSet,
        SolverFactory,
        Var,
        value,
    )
    from pyomo.opt import assert_optimal_termination
    from pymoo.algorithms.soo.nonconvex.ga import GA
    from pymoo.core.problem import ElementwiseProblem
    from pymoo.operators.crossover.pntx import TwoPointCrossover
    from pymoo.operators.mutation.bitflip import BitflipMutation
    from pymoo.operators.sampling.rnd import BinaryRandomSampling
    from pymoo.optimize import minimize


    DURATIONS = (8, 7, 6, 5, 4)
    SEED = 7


    def loads(assignment):
        a = sum(duration * int(bit) for duration, bit in zip(DURATIONS, assignment))
        return a, sum(DURATIONS) - a


    class SchedulingProblem(ElementwiseProblem):
        def __init__(self):
            super().__init__(n_var=len(DURATIONS), n_obj=1, xl=0, xu=1, vtype=bool)

        def _evaluate(self, x, out, *args, **kwargs):
            out["F"] = max(loads(x))


    algorithm = GA(
        pop_size=20,
        sampling=BinaryRandomSampling(),
        crossover=TwoPointCrossover(),
        mutation=BitflipMutation(),
        eliminate_duplicates=False,
    )
    result = minimize(SchedulingProblem(), algorithm, ("n_gen", 30), seed=SEED)
    if result.X is None or result.F is None:
        raise RuntimeError("The genetic algorithm did not return a solution")
    if not np.all(np.isin(result.X, (0, 1))):
        raise ValueError(f"Invalid binary assignment: {result.X}")
    assignment = result.X.astype(int)
    load_a, load_b = loads(assignment)
    print(
        f"method=ga assignment={','.join(map(str, assignment))} "
        f"load_a={load_a} load_b={load_b} makespan={max(load_a, load_b)} "
        f"evaluations={result.algorithm.evaluator.n_eval} seed={SEED}"
    )

    model = ConcreteModel()
    model.jobs = RangeSet(0, len(DURATIONS) - 1)
    model.assignment = Var(model.jobs, domain=Binary)
    model.makespan = Var(domain=NonNegativeReals)
    model.load_a = Constraint(
        expr=model.makespan >= sum(DURATIONS[i] * model.assignment[i] for i in model.jobs)
    )
    model.load_b = Constraint(
        expr=model.makespan
        >= sum(DURATIONS[i] * (1 - model.assignment[i]) for i in model.jobs)
    )
    model.objective = Objective(expr=model.makespan)
    solver_result = SolverFactory("appsi_highs").solve(model)
    assert_optimal_termination(solver_result)
    exact = [round(value(model.assignment[i])) for i in model.jobs]
    exact_a, exact_b = loads(exact)
    print(
        f"method=exact assignment={','.join(map(str, exact))} "
        f"load_a={exact_a} load_b={exact_b} makespan={value(model.makespan)}"
    )
    return


if __name__ == "__main__":
    app.run()
