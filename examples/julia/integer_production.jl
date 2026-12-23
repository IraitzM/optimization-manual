using JuMP
import HiGHS

model = Model(HiGHS.Optimizer)
set_silent(model)

@variable(model, x >= 0, Int)
@variable(model, y >= 0, Int)
@variable(model, active, Bin)
@constraint(model, 2x + y <= 10)
@constraint(model, x + 2y <= 8)
@constraint(model, y <= 4active)
@objective(model, Max, 3x + 2y - 1.5active)

optimize!(model)
is_solved_and_feasible(model) || error("Solver did not find an optimal solution: $(termination_status(model))")

println("A: $(value(x))")
println("B: $(value(y))")
println("Active: $(value(active))")
println("Profit: $(objective_value(model))")
