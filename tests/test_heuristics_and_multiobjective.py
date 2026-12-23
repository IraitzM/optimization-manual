import itertools
import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DURATIONS = (8, 7, 6, 5, 4)


def python_example(name):
    return [
        "uv",
        "run",
        "--locked",
        "--project",
        "examples/python",
        "python",
        f"examples/python/{name}.py",
    ]


def output_lines(command):
    output = subprocess.run(
        command, cwd=ROOT, check=True, capture_output=True, text=True
    ).stdout
    return [dict(field.split("=", 1) for field in line.split()) for line in output.splitlines()]


class HeuristicsAndMultiobjectiveTests(unittest.TestCase):
    def test_schedule_is_feasible_and_compared_with_exact_optimum(self):
        rows = output_lines(python_example("heuristic_schedule"))
        results = {row["method"]: row for row in rows}
        self.assertEqual(set(results), {"ga", "exact"})
        optimum = min(
            max(
                sum(duration * bit for duration, bit in zip(DURATIONS, assignment)),
                sum(duration * (1 - bit) for duration, bit in zip(DURATIONS, assignment)),
            )
            for assignment in itertools.product((0, 1), repeat=len(DURATIONS))
        )
        self.assertEqual(optimum, 15)
        for result in results.values():
            assignment = [int(bit) for bit in result["assignment"].split(",")]
            self.assertEqual(len(assignment), len(DURATIONS))
            self.assertTrue(all(bit in (0, 1) for bit in assignment))
            load_a = sum(duration * bit for duration, bit in zip(DURATIONS, assignment))
            load_b = sum(DURATIONS) - load_a
            self.assertEqual(int(result["load_a"]), load_a)
            self.assertEqual(int(result["load_b"]), load_b)
            self.assertAlmostEqual(float(result["makespan"]), max(load_a, load_b))
            self.assertGreaterEqual(float(result["makespan"]), optimum)
        self.assertAlmostEqual(float(results["exact"]["makespan"]), optimum)
        self.assertEqual(int(results["ga"]["evaluations"]), 600)

    def test_epsilon_constraint_agrees_across_languages(self):
        commands = {
            "Julia": ["julia", "--project=examples/julia", "examples/julia/multiobjective_epsilon.jl"],
            "Python": python_example("multiobjective_epsilon"),
            "Rust": [
                "cargo",
                "run",
                "--quiet",
                "--locked",
                "--manifest-path",
                "examples/rust/Cargo.toml",
                "--bin",
                "multiobjective_epsilon",
            ],
        }
        for language, command in commands.items():
            with self.subTest(language=language):
                rows = output_lines(command)
                self.assertEqual(len(rows), 3)
                for row, (cap, share, cost, emissions) in zip(
                    rows, ((10, 0, 2, 10), (6, 0.5, 6, 6), (2, 1, 10, 2))
                ):
                    self.assertAlmostEqual(float(row["cap"]), cap)
                    self.assertAlmostEqual(float(row["share"]), share)
                    self.assertAlmostEqual(float(row["cost"]), cost)
                    self.assertAlmostEqual(float(row["emissions"]), emissions)
                    self.assertLessEqual(float(row["emissions"]), cap + 1e-7)

    def test_nsga2_returns_feasible_tradeoffs_near_exact_points(self):
        rows = output_lines(python_example("multiobjective_nsga2"))
        summary, points = rows[0], rows[1:]
        self.assertEqual(int(summary["count"]), len(points))
        self.assertEqual(int(summary["evaluations"]), 2000)
        self.assertGreaterEqual(len(points), 3)
        for point in points:
            share = float(point["share"])
            self.assertGreaterEqual(share, 0)
            self.assertLessEqual(share, 1)
            self.assertAlmostEqual(float(point["cost"]), 2 + 8 * share)
            self.assertAlmostEqual(float(point["emissions"]), 10 - 8 * share)
        for target in (0, 0.5, 1):
            self.assertLess(min(abs(float(point["share"]) - target) for point in points), 0.1)


if __name__ == "__main__":
    unittest.main()
