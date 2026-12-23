using JuMP
import HiGHS

for cap in (10.0, 6.0, 2.0)
    model = Model(HiGHS.Optimizer)
    set_silent(model)
    @variable(model, 0 <= share <= 1)
    @constraint(model, 10 - 8share <= cap)
    @objective(model, Min, 2 + 8share)
    optimize!(model)
    is_solved_and_feasible(model) || error("Solver did not find an optimal solution: $(termination_status(model))")

    x = value(share)
    println("cap=$cap share=$x cost=$(objective_value(model)) emissions=$(10 - 8x)")
end
