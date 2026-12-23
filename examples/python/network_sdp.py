import cvxpy as cp
import numpy as np


x = cp.Variable(nonneg=True)
y = cp.Variable(nonneg=True)
t = cp.Variable()
off_diagonal = np.sqrt(3) / 2 * (x - y)
matrix = cp.bmat(
    [
        [2 + (x + y) / 2 - t, off_diagonal],
        [off_diagonal, 3 * (x + y) / 2 - t],
    ]
)
problem = cp.Problem(cp.Maximize(t), [x + y <= 1, matrix >> 0])
problem.solve(solver=cp.CLARABEL)
if problem.status != cp.OPTIMAL:
    raise RuntimeError(f"SDP did not solve to optimality: {problem.status}")

x_value, y_value, bound = float(x.value), float(y.value), float(t.value)
laplacian = np.array(
    [[1 + x_value, -1, -x_value], [-1, 1 + y_value, -y_value], [-x_value, -y_value, x_value + y_value]]
)
connectivity = np.linalg.eigvalsh(laplacian)[1]
print(f"x={x_value} y={y_value} bound={bound} connectivity={connectivity}")
