using JuMP
import HiGHS

model = Model(HiGHS.Optimizer)
set_silent(model)

@variable(model, x >= 0)
@variable(model, y >= 0)
@constraint(model, 2x + y <= 10)
@constraint(model, x + 2y <= 8)
@objective(model, Max, 3x + 2y)

optimize!(model)
is_solved_and_feasible(model) || error("Solver did not find an optimal solution: $(termination_status(model))")

println("A: $(value(x))")
println("B: $(value(y))")
println("Profit: $(objective_value(model))")
