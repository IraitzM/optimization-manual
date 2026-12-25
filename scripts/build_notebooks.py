#!/usr/bin/env python3
"""Generate browser-ready notebooks from the canonical example scripts.

The plain scripts under examples/ remain the source of truth: they are what the
cross-language tests run. This script turns each one into a notebook that can be
opened without cloning the repository or building an environment:

* Python: marimo notebooks with PEP 723 inline dependencies (open in molab).
* Julia: Pluto notebooks with the repository's Julia environment embedded.
* Rust: jupytext scripts and notebooks for the evcxr Jupyter kernel.

Run with --check to verify that the checked-in notebooks are up to date.
"""

from __future__ import annotations

import argparse
import json
import sys
import textwrap
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"

PYTHON_DEPS = {
    "distribution_case": ["pyomo>=6.8,<7", "highspy>=1.9,<2"],
    "heuristic_schedule": [
        "numpy>=1.23.5,<3",
        "pyomo>=6.8,<7",
        "highspy>=1.9,<2",
        "pymoo>=0.6.1,<0.7",
    ],
    "integer_production": ["pyomo>=6.8,<7", "highspy>=1.9,<2"],
    "linear_regression": [],
    "multiobjective_epsilon": ["pyomo>=6.8,<7", "highspy>=1.9,<2"],
    "multiobjective_nsga2": ["pymoo>=0.6.1,<0.7"],
    "network_sdp": ["cvxpy>=1.6,<2", "numpy>=1.23.5,<3"],
    "nonconvex_starts": ["scipy>=1.15,<2"],
    "quadratic_targets": ["pyomo>=6.8,<7", "highspy>=1.9,<2"],
    "resource_allocation": ["pyomo>=6.8,<7", "highspy>=1.9,<2"],
    "uncertain_demand": ["pyomo>=6.8,<7", "highspy>=1.9,<2"],
}

RUST_SOURCES = {
    "resource_allocation": "examples/rust/src/main.rs",
    "distribution_case": "examples/rust/src/bin/distribution_case.rs",
    "integer_production": "examples/rust/src/bin/integer_production.rs",
    "linear_regression": "examples/rust/src/bin/linear_regression.rs",
    "multiobjective_epsilon": "examples/rust/src/bin/multiobjective_epsilon.rs",
    "network_sdp": "examples/rust/src/bin/network_sdp.rs",
    "nonconvex_starts": "examples/rust/src/bin/nonconvex_starts.rs",
    "quadratic_targets": "examples/rust/src/bin/quadratic_targets.rs",
    "uncertain_demand": "examples/rust/src/bin/uncertain_demand.rs",
}

RUST_FEATURES = {
    "resource_allocation": ["highs"],
    "distribution_case": ["highs"],
    "integer_production": ["highs"],
    "linear_regression": [],
    "multiobjective_epsilon": ["highs"],
    "network_sdp": ["clarabel-sdp-openblas"],
    "nonconvex_starts": ["pounce"],
    "quadratic_targets": ["highs"],
    "uncertain_demand": ["highs"],
}


TITLES = {
    "network_sdp": "Network SDP",
    "multiobjective_epsilon": "Multi-objective epsilon",
    "multiobjective_nsga2": "NSGA-II trade-off",
    "heuristic_schedule": "Heuristic scheduling",
}


def title_for(name: str) -> str:
    return TITLES.get(name, name.replace("_", " ").capitalize())


def strip_main_guard(source: str) -> str:
    """Turn a script's ``if __name__ == "__main__":`` block into top-level code."""
    lines = source.splitlines()
    for index, line in enumerate(lines):
        if line.strip() == 'if __name__ == "__main__":':
            body = []
            for following in lines[index + 1 :]:
                if following.strip() == "":
                    body.append("")
                elif following.startswith(("    ", "\t")):
                    body.append(textwrap.dedent(following))
                else:
                    break
            lines = lines[:index] + body
            break
    return "\n".join(lines).rstrip() + "\n"


def python_notebook(name: str, source: str) -> str:
    deps = ["marimo", *PYTHON_DEPS[name]]
    header = [
        "# /// script",
        '# requires-python = ">=3.10"',
        "# dependencies = [",
        *[f'#     "{dep}",' for dep in deps],
        "# ]",
        "# ///",
        "",
    ]
    body = textwrap.indent(strip_main_guard(source).rstrip(), "    ")
    return (
        "\n".join(header)
        + "import marimo\n\n"
        + '__generated_with = "0.26.1"\n'
        + 'app = marimo.App(width="medium")\n\n\n'
        + "@app.cell\n"
        + "def _():\n"
        + body
        + "\n    return\n\n\n"
        + 'if __name__ == "__main__":\n'
        + "    app.run()\n"
    )


def pluto_id(name: str, part: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"optimization-manual/{name}/{part}"))


def julia_notebook(name: str, source: str, project: str, manifest: str) -> str:
    markdown_id = pluto_id(name, "markdown")
    code_id = pluto_id(name, "code")
    project_id = "00000000-0000-0000-0000-000000000001"
    manifest_id = "00000000-0000-0000-0000-000000000002"
    title = title_for(name)

    imports: list[str] = []
    body_lines: list[str] = []
    seen_body = False
    for line in source.rstrip().splitlines():
        stripped = line.strip()
        if not seen_body and stripped.startswith(("using ", "import ")):
            imports.append(stripped)
            continue
        if stripped:
            seen_body = True
        if seen_body:
            body_lines.append(line)

    cells: list[tuple[str, str]] = []
    for index, statement in enumerate(imports, start=1):
        cells.append((pluto_id(name, f"import-{index}"), statement))
    body = "\n".join(body_lines).strip("\n")
    cells.append((code_id, "begin\n" + textwrap.indent(body, "    ") + "\nend"))

    rendered_cells = "\n\n".join(f"# ╔═╡ {cell_id}\n{content}" for cell_id, content in cells)
    cell_order = [markdown_id, *[cell_id for cell_id, _ in cells], project_id, manifest_id]
    order_lines = ["# ╔═╡ Cell order:", f"# ╟─{cell_order[0]}"]
    for cell_id in cell_order[1:]:
        order_lines.append(f"# ╠═{cell_id}")

    return f"""### A Pluto.jl notebook ###
# v1.0.4

using Markdown
using InteractiveUtils

# This Pluto notebook uses @bind for interactivity. When running this notebook outside of Pluto, the following 'mock version' of @bind gives bound variables a default value (instead of an error).
macro bind(def, element)
    #! format: off
    return quote
        local iv = try Base.loaded_modules[Base.PkgId(Base.UUID("6e696c72-6542-2067-7265-42206c756150"), "AbstractPlutoDingetjes")].Bonds.initial_value catch; b -> missing; end
        local el = $(esc(element))
        global $(esc(def)) = Core.applicable(Base.get, el) ? Base.get(el) : iv(el)
        el
    end
    #! format: on
end

# ╔═╡ {markdown_id}
md\"\"\"
# {title}

Runnable example for the Optimization Manual.
\"\"\"

{rendered_cells}

# ╔═╡ {project_id}
PLUTO_PROJECT_TOML_CONTENTS = \"\"\"
{project.rstrip()}
\"\"\"

# ╔═╡ {manifest_id}
PLUTO_MANIFEST_TOML_CONTENTS = \"\"\"
{manifest.rstrip()}
\"\"\"

{chr(10).join(order_lines)}
"""


def rust_code(source: str) -> str:
    if "fn main()" not in source:
        raise ValueError("Rust example has no fn main()")
    returns_result = "fn main() -> Result<" in source
    code = source.replace("fn main()", "fn run()", 1).rstrip()
    code += "\n\nrun().unwrap();\n" if returns_result else "\n\nrun();\n"
    return code


def rust_cells(name: str, source: str) -> list[tuple[str, str]]:
    cells: list[tuple[str, str]] = [
        ("markdown", f"# {title_for(name)}\n\nRunnable example for the Optimization Manual."),
    ]
    features = RUST_FEATURES[name]
    if features:
        feature_list = ", ".join(f'"{feature}"' for feature in features)
        cells.append(
            ("code", f':dep oximo = {{ version = "0.9", features = [{feature_list}] }}')
        )
    cells.append(("code", rust_code(source)))
    return cells


def rust_script(cells: list[tuple[str, str]]) -> str:
    chunks = []
    for kind, content in cells:
        marker = "// %% [markdown]" if kind == "markdown" else "// %%"
        if kind == "markdown":
            body = "\n".join(f"// {line}" if line else "//" for line in content.splitlines())
        elif content.startswith(":dep "):
            body = "\n".join(f"// {line}" for line in content.splitlines())
        else:
            body = content
        chunks.append(f"{marker}\n{body}")
    return "\n\n".join(chunks) + "\n"


def rust_ipynb(name: str, cells: list[tuple[str, str]]) -> str:
    notebook = {
        "cells": [
            {
                "cell_type": kind,
                "id": uuid.uuid5(uuid.NAMESPACE_URL, f"optimization-manual/rust/{name}/{index}").hex,
                "metadata": {},
                "source": content.splitlines(keepends=True),
                **({"outputs": [], "execution_count": None} if kind == "code" else {}),
            }
            for index, (kind, content) in enumerate(cells)
        ],
        "metadata": {
            "kernelspec": {
                "display_name": "Rust",
                "language": "rust",
                "name": "rust",
            },
            "language_info": {"name": "rust"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    return json.dumps(notebook, indent=1, ensure_ascii=False) + "\n"


def expected_files() -> dict[Path, str]:
    files: dict[Path, str] = {}

    for path in sorted((EXAMPLES / "python").glob("*.py")):
        if path.name == "plot_examples.py":
            continue
        name = path.stem
        if name not in PYTHON_DEPS:
            raise KeyError(f"No dependency list for Python example {name}")
        files[EXAMPLES / "python" / "notebooks" / f"{name}.py"] = python_notebook(
            name, path.read_text()
        )

    julia_dir = EXAMPLES / "julia"
    project = (julia_dir / "Project.toml").read_text()
    manifest = (julia_dir / "Manifest.toml").read_text()
    for path in sorted(julia_dir.glob("*.jl")):
        name = path.stem
        files[julia_dir / "notebooks" / f"{name}.jl"] = julia_notebook(
            name, path.read_text(), project, manifest
        )

    for name, relative in RUST_SOURCES.items():
        cells = rust_cells(name, (ROOT / relative).read_text())
        base = EXAMPLES / "rust" / "notebooks"
        files[base / f"{name}.rs"] = rust_script(cells)
        files[base / f"{name}.ipynb"] = rust_ipynb(name, cells)

    return files


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="only verify checked-in files")
    args = parser.parse_args()

    files = expected_files()
    stale = []
    for path, content in files.items():
        if path.exists() and path.read_text() == content:
            continue
        stale.append(path)
        if not args.check:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)

    if args.check:
        if stale:
            for path in stale:
                print(f"stale: {path.relative_to(ROOT)}", file=sys.stderr)
            return 1
        print(f"All {len(files)} generated notebooks are up to date.")
    else:
        print(f"Generated {len(files)} notebooks ({len(stale)} updated).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
