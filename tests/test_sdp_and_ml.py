import contextlib
import importlib.util
import io
import math
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]


def commands(example, rust_feature=None):
    rust = [
        "cargo", "run", "--quiet", "--locked", "--manifest-path",
        "examples/rust/Cargo.toml",
    ]
    if rust_feature:
        rust += ["--features", rust_feature]
    rust += ["--bin", example]
    return {
        "Julia": ["julia", "--project=examples/julia", f"examples/julia/{example}.jl"],
        "Python": [
            "uv", "run", "--locked", "--project", "examples/python",
            "python", f"examples/python/{example}.py",
        ],
        "Rust": rust,
    }


def run_example(command, prefix):
    output = subprocess.run(
        command, cwd=ROOT, check=True, capture_output=True, text=True
    ).stdout
    line = next(line for line in output.splitlines() if line.startswith(prefix))
    return {key: float(value) for key, value in (item.split("=") for item in line.split())}


class SemidefiniteTests(unittest.TestCase):
    def test_network_optimum_and_psd_constraint(self):
        for language, command in commands("network_sdp", "sdp").items():
            with self.subTest(language=language):
                result = run_example(command, "x=")
                x, y, t = result["x"], result["y"], result["bound"]
                self.assertGreaterEqual(x, -1e-6)
                self.assertGreaterEqual(y, -1e-6)
                self.assertLessEqual(x + y, 1 + 1e-6)
                self.assertAlmostEqual(x, 0.5, delta=1e-4)
                self.assertAlmostEqual(y, 0.5, delta=1e-4)
                self.assertAlmostEqual(t, 1.5, delta=1e-5)
                # The two nonzero Laplacian eigenvalues are 1+s +/- sqrt(1-s+s^2-3xy).
                s = x + y
                connectivity = 1 + s - math.sqrt(max(0.0, 1 - s + s * s - 3 * x * y))
                self.assertGreaterEqual(connectivity - t, -1e-6)
                self.assertAlmostEqual(result["connectivity"], connectivity, delta=1e-6)


class RegressionTests(unittest.TestCase):
    def test_training_and_holdout(self):
        for language, command in commands("linear_regression").items():
            with self.subTest(language=language):
                result = run_example(command, "initial_loss=")
                self.assertAlmostEqual(result["initial_loss"], 9)
                self.assertAlmostEqual(result["initial_grad_weight"], -8)
                self.assertAlmostEqual(result["initial_grad_bias"], -2)
                weight, bias = result["weight"], result["bias"]
                self.assertAlmostEqual(weight, 2, delta=1e-6)
                self.assertAlmostEqual(bias, 1, delta=1e-6)
                train_loss = sum(
                    (weight * x + bias - (2 * x + 1)) ** 2 for x in range(-2, 3)
                ) / 5
                holdout_loss = (3 * weight + bias - 7) ** 2
                self.assertAlmostEqual(result["train_loss"], train_loss, delta=1e-15)
                self.assertAlmostEqual(result["holdout_loss"], holdout_loss, delta=1e-15)
                self.assertLess(holdout_loss, 1e-12)

    def test_changing_holdout_does_not_change_fitted_parameters(self):
        path = ROOT / "examples/python/linear_regression.py"
        spec = importlib.util.spec_from_file_location("linear_regression", path)
        if spec is None or spec.loader is None:
            self.fail(f"Cannot load {path}")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        output = io.StringIO()
        with patch.object(module, "HOLDOUT", [(3.0, 100.0)]), contextlib.redirect_stdout(output):
            module.main()
        result = {
            key: float(value)
            for key, value in (item.split("=") for item in output.getvalue().split())
        }
        self.assertAlmostEqual(result["weight"], 2, delta=1e-6)
        self.assertAlmostEqual(result["bias"], 1, delta=1e-6)
        self.assertAlmostEqual(
            result["holdout_loss"], (3 * result["weight"] + result["bias"] - 100) ** 2
        )


if __name__ == "__main__":
    unittest.main()
