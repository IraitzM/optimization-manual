import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
COMMANDS = {
    "Julia": ["julia", "--project=examples/julia", "examples/julia/distribution_case.jl"],
    "Python": [
        "uv", "run", "--locked", "--project", "examples/python",
        "python", "examples/python/distribution_case.py",
    ],
    "Rust": [
        "cargo", "run", "--quiet", "--locked", "--manifest-path",
        "examples/rust/Cargo.toml", "--bin", "distribution_case",
    ],
}
WAREHOUSES = ("A", "B")
STORES = ("north", "central", "south")
DEMAND = (4, 6, 5)
COST = ((1, 3, 6), (5, 2, 1))
PENALTY = (20, 12, 8)
SCENARIOS = {
    "normal": ((8, 7), 25, (0, 0, 0)),
    "disrupted": ((7, 7), 31, (0, 0, 1)),
}


class DistributionTests(unittest.TestCase):
    def test_solutions_obey_original_constraints_and_costs(self):
        for language, command in COMMANDS.items():
            with self.subTest(language=language):
                output = subprocess.run(
                    command, cwd=ROOT, check=True, capture_output=True, text=True
                ).stdout
                plans = {}
                for line in output.splitlines():
                    if not line.startswith("scenario="):
                        continue
                    fields = dict(item.split("=", 1) for item in line.split())
                    plan = plans.setdefault(fields["scenario"], {"routes": {}, "shortages": {}})
                    if "total_cost" in fields:
                        self.assertNotIn("cost", plan)
                        plan["cost"] = float(fields["total_cost"])
                    elif "warehouse" in fields:
                        route = (fields["warehouse"], fields["store"])
                        self.assertNotIn(route, plan["routes"])
                        plan["routes"][route] = float(fields["shipment"])
                    else:
                        self.assertNotIn(fields["store"], plan["shortages"])
                        plan["shortages"][fields["store"]] = float(fields["shortage"])

                self.assertEqual(set(plans), set(SCENARIOS))
                for scenario, (capacities, expected_cost, expected_shortage) in SCENARIOS.items():
                    plan = plans[scenario]
                    self.assertEqual(
                        set(plan["routes"]),
                        {(warehouse, store) for warehouse in WAREHOUSES for store in STORES},
                    )
                    self.assertEqual(set(plan["shortages"]), set(STORES))
                    calculated_cost = 0
                    for i, warehouse in enumerate(WAREHOUSES):
                        used = sum(plan["routes"][warehouse, store] for store in STORES)
                        self.assertLessEqual(used, capacities[i] + 1e-7)
                        for j, store in enumerate(STORES):
                            shipment = plan["routes"][warehouse, store]
                            self.assertGreaterEqual(shipment, -1e-7)
                            calculated_cost += COST[i][j] * shipment
                    for j, store in enumerate(STORES):
                        shortage = plan["shortages"][store]
                        self.assertGreaterEqual(shortage, -1e-7)
                        self.assertAlmostEqual(shortage, expected_shortage[j])
                        self.assertAlmostEqual(
                            sum(plan["routes"][warehouse, store] for warehouse in WAREHOUSES)
                            + shortage,
                            DEMAND[j],
                        )
                        calculated_cost += PENALTY[j] * shortage
                    self.assertAlmostEqual(plan["cost"], calculated_cost)
                    self.assertAlmostEqual(plan["cost"], expected_cost)


if __name__ == "__main__":
    unittest.main()
