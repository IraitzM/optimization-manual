import re
import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def run_example(language, example):
    commands = {
        "Julia": ["julia", "--project=examples/julia", f"examples/julia/{example}.jl"],
        "Python": [
            "uv",
            "run",
            "--locked",
            "--project",
            "examples/python",
            "python",
            f"examples/python/{example}.py",
        ],
        "Rust": [
            "cargo",
            "run",
            "--quiet",
            "--locked",
            "--manifest-path",
            "examples/rust/Cargo.toml",
            "--bin",
            example,
        ],
    }
    output = subprocess.run(
        commands[language], cwd=ROOT, check=True, capture_output=True, text=True
    ).stdout
    return {
        name: float(number)
        for name, number in re.findall(
            r"^(A|B|Deviation|Active|Profit): ([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)$",
            output,
            re.MULTILINE,
        )
    }


class AdvancedExampleTests(unittest.TestCase):
    def test_quadratic_targets(self):
        for language in ("Julia", "Python", "Rust"):
            with self.subTest(language=language):
                result = run_example(language, "quadratic_targets")
                a, b = result["A"], result["B"]
                self.assertGreaterEqual(a, -1e-6)
                self.assertGreaterEqual(b, -1e-6)
                self.assertLessEqual(a + b, 3 + 1e-6)
                self.assertAlmostEqual(a, 2.5, places=5)
                self.assertAlmostEqual(b, 0.5, places=5)
                self.assertAlmostEqual(result["Deviation"], (a - 3) ** 2 + (b - 1) ** 2)
                self.assertAlmostEqual(result["Deviation"], 0.5, places=5)

    def test_integer_production(self):
        for language in ("Julia", "Python", "Rust"):
            with self.subTest(language=language):
                result = run_example(language, "integer_production")
                a, b, active = result["A"], result["B"], result["Active"]
                for number in (a, b, active):
                    self.assertGreaterEqual(number, -1e-6)
                    self.assertAlmostEqual(number, round(number), places=5)
                self.assertIn(round(active), (0, 1))
                self.assertLessEqual(2 * a + b, 10 + 1e-6)
                self.assertLessEqual(a + 2 * b, 8 + 1e-6)
                self.assertLessEqual(b, 4 * active + 1e-6)
                self.assertAlmostEqual(result["Profit"], 3 * a + 2 * b - 1.5 * active)
                self.assertAlmostEqual(result["Profit"], 15)


if __name__ == "__main__":
    unittest.main()
