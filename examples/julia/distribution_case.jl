using JuMP
import HiGHS

const WAREHOUSES = ("A", "B")
const STORES = ("north", "central", "south")
const COST = [1.0 3.0 6.0; 5.0 2.0 1.0]
const DEMAND = [4.0, 6.0, 5.0]
const PENALTY = [20.0, 12.0, 8.0]

function solve_case(name, capacity)
    model = Model(HiGHS.Optimizer)
    set_silent(model)
    @variable(model, shipment[1:2, 1:3] >= 0)
    @variable(model, shortage[1:3] >= 0)
    @constraint(model, [i in 1:2], sum(shipment[i, j] for j in 1:3) <= capacity[i])
    @constraint(model, [j in 1:3], sum(shipment[i, j] for i in 1:2) + shortage[j] == DEMAND[j])
    @objective(model, Min, sum(COST[i, j] * shipment[i, j] for i in 1:2, j in 1:3) +
                           sum(PENALTY[j] * shortage[j] for j in 1:3))
    optimize!(model)
    is_solved_and_feasible(model) || error("Solver did not find an optimal solution: $(termination_status(model))")

    println("scenario=$name total_cost=$(objective_value(model))")
    for i in 1:2, j in 1:3
        println("scenario=$name warehouse=$(WAREHOUSES[i]) store=$(STORES[j]) shipment=$(value(shipment[i, j]))")
    end
    for j in 1:3
        println("scenario=$name store=$(STORES[j]) shortage=$(value(shortage[j]))")
    end
end

solve_case("normal", [8.0, 7.0])
solve_case("disrupted", [7.0, 7.0])
