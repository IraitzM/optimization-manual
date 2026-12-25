import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SVG = "{http://www.w3.org/2000/svg}"


class VisualizationTests(unittest.TestCase):
    def test_examples_generate_labeled_figures(self):
        labels = {
            "energy-pareto": ("Analytical Pareto front", "NSGA-II (seed 7)", "Exact cap solves"),
            "schedule-gantt": ("Machine A", "Machine B", "Makespan: 15"),
            "distribution-networks": ("Normal: total cost 25", "Disrupted: total cost 31", "shortage 1 t"),
            "regression-training": ("Training points", "Holdout", "Training loss"),
            "linear-objective-lines": ("Profit = 16", "Optimum (4, 2)"),
            "convexity": ("Convex set", "Nonconvex set", "Convex function", "Nonconvex function"),
            "lp-outcomes": ("Feasible region", "Infeasible", "Unbounded"),
            "quadratic-kkt": ("Target (3, 1)", "Optimum (2.5, 0.5)", "∇f = (−1, −1)"),
            "nonconvex-paths": ("SciPy BFGS iterates from two starting points",),
            "integer-lattice": ("z = 0 best: profit 15", "z = 1 best: 16 − 1.5 = 14.5"),
            "two-stage-cost": (
                "Scenario-based: q = 4, cost 12", "Mean-demand: q = 6, cost 13.5", "Cut θ ≥ 9 − q/4",
            ),
            "weighted-sum-gap": ("Plan A", "Plan B", "Plan C"),
            "sdp-connectivity": ("SDP solution, λ₂ = 1.50",),
            "distribution-flow": ("Warehouse A", "shortage, penalty 20"),
            "schedule-comparison": (
                "Baseline: makespan 21", "Balanced: makespan 15",
                "Machine B starts at hour 3: makespan 17",
            ),
            "regression-learning-rates": ("η = 0.55 (diverges)", "Minimum (2, 1)"),
        }
        with tempfile.TemporaryDirectory() as directory:
            subprocess.run(
                [
                    "uv", "run", "--locked", "--project", "examples/python",
                    "python", "examples/python/plot_examples.py",
                    "--output-dir", directory,
                ],
                cwd=ROOT, check=True, capture_output=True, text=True,
            )
            for name, expected in labels.items():
                with self.subTest(figure=name):
                    root = ET.parse(Path(directory) / f"{name}.svg").getroot()
                    self.assertEqual(root.tag, SVG + "svg")
                    text = {"".join(node.itertext()).strip() for node in root.iter(SVG + "text")}
                    self.assertTrue(set(expected).issubset(text), text)


if __name__ == "__main__":
    unittest.main()
