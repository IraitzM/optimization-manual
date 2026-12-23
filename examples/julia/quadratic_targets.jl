using JuMP
import HiGHS

model = Model(HiGHS.Optimizer)
set_silent(model)

@variable(model, x >= 0)
@variable(model, y >= 0)
@constraint(model, x + y <= 3)
@objective(model, Min, (x - 3)^2 + (y - 1)^2)

optimize!(model)
is_solved_and_feasible(model) || error("Solver did not find an optimal solution: $(termination_status(model))")

println("A: $(value(x))")
println("B: $(value(y))")
println("Deviation: $(objective_value(model))")
