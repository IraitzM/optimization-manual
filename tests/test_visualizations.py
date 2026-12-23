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
