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
        Binary,
        ConcreteModel,
        Constraint,
        NonNegativeIntegers,
        Objective,
        SolverFactory,
        Var,
        maximize,
        value,
    )
    from pyomo.opt import assert_optimal_termination


    model = ConcreteModel()
    model.x = Var(domain=NonNegativeIntegers)
    model.y = Var(domain=NonNegativeIntegers)
    model.setup = Var(domain=Binary)
    model.labor = Constraint(expr=2 * model.x + model.y <= 10)
    model.material = Constraint(expr=model.x + 2 * model.y <= 8)
    model.activation = Constraint(expr=model.y <= 4 * model.setup)
    model.profit = Objective(
        expr=3 * model.x + 2 * model.y - 1.5 * model.setup, sense=maximize
    )

    result = SolverFactory("appsi_highs").solve(model)
    assert_optimal_termination(result)

    print(f"A: {value(model.x)}")
    print(f"B: {value(model.y)}")
    print(f"Active: {value(model.setup)}")
    print(f"Profit: {value(model.profit)}")
    return


if __name__ == "__main__":
    app.run()
