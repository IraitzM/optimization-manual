# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "marimo",
#     "pyomo>=6.8,<7",
#     "highspy>=1.9,<2",
# ]
# ///
import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    from pyomo.environ import (
        ConcreteModel,
        Constraint,
        NonNegativeReals,
        Objective,
        SolverFactory,
        Var,
        value,
    )
    from pyomo.opt import assert_optimal_termination


    model = ConcreteModel()
    model.x = Var(domain=NonNegativeReals)
    model.y = Var(domain=NonNegativeReals)
    model.capacity = Constraint(expr=model.x + model.y <= 3)
    model.deviation = Objective(expr=(model.x - 3) ** 2 + (model.y - 1) ** 2)

    result = SolverFactory("highs").solve(model)
    assert_optimal_termination(result)

    print(f"A: {value(model.x)}")
    print(f"B: {value(model.y)}")
    print(f"Deviation: {value(model.deviation)}")
    return


if __name__ == "__main__":
    app.run()
