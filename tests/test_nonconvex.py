import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
COMMANDS = {
    "Julia": ["julia", "--project=examples/julia", "examples/julia/nonconvex_starts.jl"],
    "Python": [
        "uv",
        "run",
        "--locked",
        "--project",
        "examples/python",
        "python",
        "examples/python/nonconvex_starts.py",
    ],
    "Rust": [
        "cargo",
        "run",
        "--quiet",
        "--locked",
        "--manifest-path",
        "examples/rust/Cargo.toml",
        "--features",
        "nonlinear",
        "--bin",
        "nonconvex_starts",
    ],
}


class NonconvexExampleTests(unittest.TestCase):
    def test_two_starts_find_distinct_local_minima(self):
        for language, command in COMMANDS.items():
            with self.subTest(language=language):
                output = subprocess.run(
                    command, cwd=ROOT, check=True, capture_output=True, text=True
                ).stdout
                rows = []
                for line in output.splitlines():
                    if line.startswith("start="):
                        fields = dict(item.split("=", 1) for item in line.split())
                        rows.append({key: float(fields[key]) for key in ("start", "x", "f", "grad")})

                self.assertEqual(len(rows), 2, output)
                self.assertEqual({row["start"] for row in rows}, {-1.5, 1.5})
                solutions = sorted(rows, key=lambda row: row["x"])
                for row in solutions:
                    x = row["x"]
                    self.assertAlmostEqual(row["f"], (x * x - 1) ** 2 + 0.1 * x, places=6)
                    self.assertAlmostEqual(row["grad"], 4 * x * (x * x - 1) + 0.1, places=6)
                    self.assertLess(abs(row["grad"]), 1e-4)
                    self.assertGreater(12 * x * x - 4, 0)
                self.assertAlmostEqual(solutions[0]["x"], -1.01227, places=4)
                self.assertAlmostEqual(solutions[1]["x"], 0.98726, places=4)
                self.assertLess(solutions[0]["f"], solutions[1]["f"])


if __name__ == "__main__":
    unittest.main()
