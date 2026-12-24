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
        RangeSet,
        SolverFactory,
        Var,
        value,
    )
    from pyomo.opt import assert_optimal_termination


    DEMAND = (4.0, 12.0)
    PROBABILITY = (0.75, 0.25)
    SCENARIOS = ("low", "high")


    def solve_plan(demand, fixed_production=None):
        model = ConcreteModel()
        model.scenarios = RangeSet(0, 1)
        model.production = Var(domain=NonNegativeReals)
        model.shortage = Var(model.scenarios, domain=NonNegativeReals)
        model.surplus = Var(model.scenarios, domain=NonNegativeReals)
        model.balance = Constraint(
            model.scenarios,
            rule=lambda m, s: m.production + m.shortage[s] - m.surplus[s] == demand[s],
        )
        model.cost = Objective(
            expr=model.production
            + sum(
                PROBABILITY[s] * (4 * model.shortage[s] + model.surplus[s])
                for s in model.scenarios
            )
        )
        if fixed_production is not None:
            model.fixed_production = Constraint(expr=model.production == fixed_production)

        result = SolverFactory("appsi_highs").solve(model)
        assert_optimal_termination(result)
        return {
            "quantity": value(model.production),
            "cost": value(model.cost),
            "shortage": [value(model.shortage[s]) for s in model.scenarios],
            "surplus": [value(model.surplus[s]) for s in model.scenarios],
        }


    stochastic = solve_plan(DEMAND)
    mean_demand = sum(d * p for d, p in zip(DEMAND, PROBABILITY))
    mean_plan = solve_plan((mean_demand, mean_demand))
    mean_evaluated = solve_plan(DEMAND, fixed_production=mean_plan["quantity"])

    for name, plan in (("stochastic", stochastic), ("mean_demand", mean_evaluated)):
        print(f"policy={name} quantity={plan['quantity']} expected_cost={plan['cost']}")
        for s, scenario in enumerate(SCENARIOS):
            print(
                f"policy={name} scenario={scenario} "
                f"shortage={plan['shortage'][s]} surplus={plan['surplus'][s]}"
            )
    return


if __name__ == "__main__":
    app.run()
