using JuMP
using LinearAlgebra
import Clarabel

model = Model(Clarabel.Optimizer)
set_silent(model)
@variable(model, x >= 0)
@variable(model, y >= 0)
@variable(model, t)
@constraint(model, x + y <= 1)

off_diagonal = sqrt(3) / 2 * (x - y)
matrix = Symmetric([
    2 + (x + y) / 2 - t off_diagonal
    off_diagonal 3 * (x + y) / 2 - t
])
@constraint(model, matrix in PSDCone())
@objective(model, Max, t)

optimize!(model)
is_solved_and_feasible(model) || error("Solver did not find an optimal solution: $(termination_status(model))")
x_value, y_value, bound = value(x), value(y), value(t)
laplacian = [
    1 + x_value -1 -x_value
    -1 1 + y_value -y_value
    -x_value -y_value x_value + y_value
]
connectivity = eigvals(Symmetric(laplacian))[2]
println("x=$x_value y=$y_value bound=$bound connectivity=$connectivity")
