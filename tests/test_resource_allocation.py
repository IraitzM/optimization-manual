import re
import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ResourceAllocationTests(unittest.TestCase):
    def test_examples_reach_the_same_feasible_optimum(self):
        commands = {
            "Julia": [
                "julia",
                "--project=examples/julia",
                "examples/julia/resource_allocation.jl",
            ],
            "Python": [
                "uv",
                "run",
                "--locked",
                "--project",
                "examples/python",
                "python",
                "examples/python/resource_allocation.py",
            ],
            "Rust": [
                "cargo",
                "run",
                "--quiet",
                "--locked",
                "--manifest-path",
                "examples/rust/Cargo.toml",
            ],
        }
        for language, command in commands.items():
            with self.subTest(language=language):
                result = subprocess.run(
                    command, cwd=ROOT, check=True, capture_output=True, text=True
                )
                values = {}
                for name in ("A", "B", "Profit"):
                    match = re.search(
                        rf"^{name}: ([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)$",
                        result.stdout,
                        re.MULTILINE,
                    )
                    self.assertIsNotNone(match, result.stdout)
                    values[name] = float(match.group(1))

                a, b = values["A"], values["B"]
                self.assertGreaterEqual(a, -1e-7)
                self.assertGreaterEqual(b, -1e-7)
                self.assertLessEqual(2 * a + b, 10 + 1e-7)
                self.assertLessEqual(a + 2 * b, 8 + 1e-7)
                self.assertAlmostEqual(values["Profit"], 3 * a + 2 * b)
                self.assertAlmostEqual(values["Profit"], 16)


if __name__ == "__main__":
    unittest.main()
