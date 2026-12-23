from pyomo.environ import (
    ConcreteModel,
    Constraint,
    NonNegativeReals,
    Objective,
    SolverFactory,
    Var,
    value,
)
from pyomo.opt import assert_optimal_termination


model = ConcreteModel()
model.x = Var(domain=NonNegativeReals)
model.y = Var(domain=NonNegativeReals)
model.capacity = Constraint(expr=model.x + model.y <= 3)
model.deviation = Objective(expr=(model.x - 3) ** 2 + (model.y - 1) ** 2)

result = SolverFactory("highs").solve(model)
assert_optimal_termination(result)

print(f"A: {value(model.x)}")
print(f"B: {value(model.y)}")
print(f"Deviation: {value(model.deviation)}")
