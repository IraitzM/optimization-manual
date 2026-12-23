import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
COMMANDS = {
    "Julia": ["julia", "--project=examples/julia", "examples/julia/uncertain_demand.jl"],
    "Python": [
        "uv",
        "run",
        "--locked",
        "--project",
        "examples/python",
        "python",
        "examples/python/uncertain_demand.py",
    ],
    "Rust": [
        "cargo",
        "run",
        "--quiet",
        "--locked",
        "--manifest-path",
        "examples/rust/Cargo.toml",
        "--bin",
        "uncertain_demand",
    ],
}
SCENARIOS = {"low": (4, 0.75), "high": (12, 0.25)}


class UncertainDemandTests(unittest.TestCase):
    def test_plans_are_evaluated_under_the_same_scenarios(self):
        for language, command in COMMANDS.items():
            with self.subTest(language=language):
                output = subprocess.run(
                    command, cwd=ROOT, check=True, capture_output=True, text=True
                ).stdout
                policies = {}
                for line in output.splitlines():
                    if not line.startswith("policy="):
                        continue
                    fields = dict(item.split("=", 1) for item in line.split())
                    policy = policies.setdefault(fields["policy"], {"scenarios": {}})
                    if "scenario" in fields:
                        policy["scenarios"][fields["scenario"]] = (
                            float(fields["shortage"]),
                            float(fields["surplus"]),
                        )
                    else:
                        policy["quantity"] = float(fields["quantity"])
                        policy["cost"] = float(fields["expected_cost"])

                self.assertEqual(set(policies), {"stochastic", "mean_demand"})
                for name, quantity, cost in (
                    ("stochastic", 4, 12),
                    ("mean_demand", 6, 13.5),
                ):
                    policy = policies[name]
                    self.assertAlmostEqual(policy["quantity"], quantity)
                    self.assertAlmostEqual(policy["cost"], cost)
                    self.assertEqual(set(policy["scenarios"]), set(SCENARIOS))
                    calculated_cost = policy["quantity"]
                    for scenario, (demand, probability) in SCENARIOS.items():
                        shortage, surplus = policy["scenarios"][scenario]
                        self.assertGreaterEqual(shortage, -1e-7)
                        self.assertGreaterEqual(surplus, -1e-7)
                        self.assertAlmostEqual(
                            policy["quantity"] + shortage - surplus, demand
                        )
                        self.assertAlmostEqual(shortage, max(demand - quantity, 0))
                        self.assertAlmostEqual(surplus, max(quantity - demand, 0))
                        calculated_cost += probability * (4 * shortage + surplus)
                    self.assertAlmostEqual(policy["cost"], calculated_cost)


if __name__ == "__main__":
    unittest.main()
