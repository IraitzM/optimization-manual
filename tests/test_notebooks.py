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

    def test_julia_notebooks_use_single_expression_cells(self):
        notebooks = sorted((ROOT / "examples/julia/notebooks").glob("*.jl"))
        self.assertGreater(len(notebooks), 0)
        for path in notebooks:
            with self.subTest(notebook=path.name):
                cells = {}
                current = None
                for line in path.read_text().splitlines():
                    if line.startswith("# ╔═╡ Cell order:"):
                        current = None
                    elif line.startswith("# ╔═╡ "):
                        current = line[len("# ╔═╡ "):]
                        cells[current] = []
                    elif current is not None:
                        cells[current].append(line)
                code_cells = [
                    "\n".join(lines).strip()
                    for cell_id, lines in cells.items()
                    if cell_id
                    not in {
                        "00000000-0000-0000-0000-000000000001",
                        "00000000-0000-0000-0000-000000000002",
                    }
                ]
                code_cells = [
                    cell for cell in code_cells if not cell.startswith('md"""')
                ]
                self.assertTrue(
                    any(
                        cell.startswith("begin\n") and cell.endswith("\nend")
                        for cell in code_cells
                    )
                )
                for cell in code_cells:
                    if cell.startswith(("using ", "import ")):
                        self.assertNotIn("\n", cell)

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
