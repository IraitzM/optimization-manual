using JuMP
import HiGHS

const DEMAND = [4.0, 12.0]
const PROBABILITY = [0.75, 0.25]
const SCENARIOS = ["low", "high"]

function solve_plan(demand; fixed_production=nothing)
    model = Model(HiGHS.Optimizer)
    set_silent(model)

    @variable(model, production >= 0)
    @variable(model, shortage[1:2] >= 0)
    @variable(model, surplus[1:2] >= 0)
    @constraint(model, [s in 1:2], production + shortage[s] - surplus[s] == demand[s])
    @objective(model, Min, production + sum(PROBABILITY[s] * (4shortage[s] + surplus[s]) for s in 1:2))

    if fixed_production !== nothing
        @constraint(model, production == fixed_production)
    end
    optimize!(model)
    is_solved_and_feasible(model) || error("Solver did not find an optimal solution: $(termination_status(model))")
    return (
        quantity=value(production),
        cost=objective_value(model),
        shortage=value.(shortage),
        surplus=value.(surplus),
    )
end

stochastic = solve_plan(DEMAND)
mean_demand = sum(DEMAND .* PROBABILITY)
mean_plan = solve_plan(fill(mean_demand, 2))
mean_evaluated = solve_plan(DEMAND; fixed_production=mean_plan.quantity)

for (name, plan) in (("stochastic", stochastic), ("mean_demand", mean_evaluated))
    println("policy=$name quantity=$(plan.quantity) expected_cost=$(plan.cost)")
    for s in 1:2
        println("policy=$name scenario=$(SCENARIOS[s]) shortage=$(plan.shortage[s]) surplus=$(plan.surplus[s])")
    end
end
