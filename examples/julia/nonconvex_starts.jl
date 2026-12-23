using Optim

objective(v) = (v[1]^2 - 1)^2 + 0.1v[1]

function gradient!(g, v)
    g[1] = 4v[1] * (v[1]^2 - 1) + 0.1
end

for start in (-1.5, 1.5)
    result = optimize(objective, gradient!, [start], LBFGS())
    Optim.converged(result) || error("Optimizer did not converge for start $start: $result")
    x = Optim.minimizer(result)[1]
    grad = 4x * (x^2 - 1) + 0.1
    println("start=$start x=$x f=$(Optim.minimum(result)) grad=$grad")
end
