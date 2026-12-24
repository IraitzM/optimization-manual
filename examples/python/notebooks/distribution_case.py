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


    WAREHOUSES = ("A", "B")
    STORES = ("north", "central", "south")
    COST = ((1.0, 3.0, 6.0), (5.0, 2.0, 1.0))
    DEMAND = (4.0, 6.0, 5.0)
    PENALTY = (20.0, 12.0, 8.0)


    def solve_case(name, capacity):
        model = ConcreteModel()
        model.warehouses = RangeSet(0, 1)
        model.stores = RangeSet(0, 2)
        model.shipment = Var(model.warehouses, model.stores, domain=NonNegativeReals)
        model.shortage = Var(model.stores, domain=NonNegativeReals)
        model.supply = Constraint(
            model.warehouses,
            rule=lambda m, i: sum(m.shipment[i, j] for j in m.stores) <= capacity[i],
        )
        model.balance = Constraint(
            model.stores,
            rule=lambda m, j: sum(m.shipment[i, j] for i in m.warehouses)
            + m.shortage[j] == DEMAND[j],
        )
        model.cost = Objective(
            expr=sum(
                COST[i][j] * model.shipment[i, j]
                for i in model.warehouses
                for j in model.stores
            )
            + sum(PENALTY[j] * model.shortage[j] for j in model.stores)
        )
        result = SolverFactory("appsi_highs").solve(model)
        assert_optimal_termination(result)

        print(f"scenario={name} total_cost={value(model.cost)}")
        for i, warehouse in enumerate(WAREHOUSES):
            for j, store in enumerate(STORES):
                print(
                    f"scenario={name} warehouse={warehouse} store={store} "
                    f"shipment={value(model.shipment[i, j])}"
                )
        for j, store in enumerate(STORES):
            print(f"scenario={name} store={store} shortage={value(model.shortage[j])}")


    solve_case("normal", (8.0, 7.0))
    solve_case("disrupted", (7.0, 7.0))
    return


if __name__ == "__main__":
    app.run()
