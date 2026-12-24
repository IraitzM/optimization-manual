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
    from pyomo.environ import ConcreteModel, Constraint, Objective, SolverFactory, Var, value
    from pyomo.opt import assert_optimal_termination


    for cap in (10.0, 6.0, 2.0):
        model = ConcreteModel()
        model.share = Var(bounds=(0, 1))
        model.emissions_cap = Constraint(expr=10 - 8 * model.share <= cap)
        model.cost = Objective(expr=2 + 8 * model.share)
        result = SolverFactory("appsi_highs").solve(model)
        assert_optimal_termination(result)

        share = value(model.share)
        print(f"cap={cap} share={share} cost={value(model.cost)} emissions={10 - 8 * share}")
    return


if __name__ == "__main__":
    app.run()
