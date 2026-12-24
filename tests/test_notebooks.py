import json
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class GeneratedNotebookTests(unittest.TestCase):
    def test_generated_notebooks_match_source_examples(self):
        subprocess.run(
            [sys.executable, "scripts/build_notebooks.py", "--check"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        )

    def test_python_notebooks_declare_inline_dependencies(self):
        notebooks = sorted((ROOT / "examples/python/notebooks").glob("*.py"))
        self.assertGreater(len(notebooks), 0)
        for path in notebooks:
            with self.subTest(notebook=path.name):
                text = path.read_text()
                self.assertTrue(text.startswith("# /// script\n"))
                self.assertIn('"marimo"', text)
                self.assertIn("app = marimo.App(", text)

    def test_rust_notebooks_use_evcxr_kernel(self):
        notebooks = sorted((ROOT / "examples/rust/notebooks").glob("*.ipynb"))
        self.assertGreater(len(notebooks), 0)
        for path in notebooks:
            with self.subTest(notebook=path.name):
                notebook = json.loads(path.read_text())
                self.assertEqual(notebook["metadata"]["kernelspec"]["name"], "rust")
                sources = [
                    "".join(cell["source"])
                    for cell in notebook["cells"]
                    if cell["cell_type"] == "code"
                ]
                self.assertTrue(any("fn run(" in source for source in sources))


if __name__ == "__main__":
    unittest.main()
