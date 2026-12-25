# Optimization Manual

An introductory Quarto book about modeling and solving optimization problems,
with examples in Julia, Python, and Rust. Worked examples cover linear, convex quadratic,
nonlinear, mixed-integer, two-stage stochastic, heuristic, multi-objective,
semidefinite, and machine-learning optimization.
Begin with [modeling fundamentals](parts/foundations/modeling.qmd), followed
by [linear programming](parts/linear/fundamentals.qmd).
The [solver workflow](parts/practice/solver-workflow.qmd) and the
[distribution](parts/cases/distribution.qmd) and
[scheduling](parts/cases/scheduling.qmd) case studies bring model checking,
reporting, and scenario comparisons together.

## Read and build the book

Install [Quarto](https://quarto.org/docs/get-started/), then run:

```sh
quarto preview
# Or generate the static book in _book/:
quarto render
```

The book does not execute its examples while rendering. Each language has a
separate environment; you only need the one you want to run.

## Run examples in your browser

The examples also have browser-ready notebooks generated from the same source
scripts:

- **Python** notebooks are marimo scripts with PEP 723 dependencies and open in
  [molab](https://molab.marimo.io/).
- **Julia** notebooks are Pluto scripts with the pinned Julia environment
  embedded and open through the book's Pluto exports; the export page includes
  a button to edit or run the notebook on Binder.
- **Rust** notebooks are evcxr Jupyter notebooks generated from jupytext
  scripts; the Binder link opens the notebook directly in JupyterLab.

| Example | Python | Julia | Rust |
| --- | --- | --- | --- |
| Resource allocation | <a href="https://molab.marimo.io/github/IraitzM/optimization-manual/blob/main/examples/python/notebooks/resource_allocation.py" target="_blank" rel="noopener noreferrer"><img src="https://marimo.io/molab-shield.svg" alt="Open in molab" /></a> | <a href="https://iraitzm.github.io/optimization-manual/pluto/resource_allocation.html" target="_blank" rel="noopener noreferrer"><img src="https://img.shields.io/badge/open%20in-Pluto.jl-6a5acd?logo=julia&logoColor=white" alt="Open in Pluto" /></a> | <a href="https://mybinder.org/v2/gh/IraitzM/optimization-manual/main?urlpath=lab/tree/examples/rust/notebooks/resource_allocation.ipynb" target="_blank" rel="noopener noreferrer"><img src="https://mybinder.org/badge_logo.svg" alt="Open in Binder" /></a> |
| Quadratic targets | <a href="https://molab.marimo.io/github/IraitzM/optimization-manual/blob/main/examples/python/notebooks/quadratic_targets.py" target="_blank" rel="noopener noreferrer"><img src="https://marimo.io/molab-shield.svg" alt="Open in molab" /></a> | <a href="https://iraitzm.github.io/optimization-manual/pluto/quadratic_targets.html" target="_blank" rel="noopener noreferrer"><img src="https://img.shields.io/badge/open%20in-Pluto.jl-6a5acd?logo=julia&logoColor=white" alt="Open in Pluto" /></a> | <a href="https://mybinder.org/v2/gh/IraitzM/optimization-manual/main?urlpath=lab/tree/examples/rust/notebooks/quadratic_targets.ipynb" target="_blank" rel="noopener noreferrer"><img src="https://mybinder.org/badge_logo.svg" alt="Open in Binder" /></a> |
| Nonlinear starts | <a href="https://molab.marimo.io/github/IraitzM/optimization-manual/blob/main/examples/python/notebooks/nonconvex_starts.py" target="_blank" rel="noopener noreferrer"><img src="https://marimo.io/molab-shield.svg" alt="Open in molab" /></a> | <a href="https://iraitzm.github.io/optimization-manual/pluto/nonconvex_starts.html" target="_blank" rel="noopener noreferrer"><img src="https://img.shields.io/badge/open%20in-Pluto.jl-6a5acd?logo=julia&logoColor=white" alt="Open in Pluto" /></a> | <a href="https://mybinder.org/v2/gh/IraitzM/optimization-manual/main?urlpath=lab/tree/examples/rust/notebooks/nonconvex_starts.ipynb" target="_blank" rel="noopener noreferrer"><img src="https://mybinder.org/badge_logo.svg" alt="Open in Binder" /></a> |
| Integer production | <a href="https://molab.marimo.io/github/IraitzM/optimization-manual/blob/main/examples/python/notebooks/integer_production.py" target="_blank" rel="noopener noreferrer"><img src="https://marimo.io/molab-shield.svg" alt="Open in molab" /></a> | <a href="https://iraitzm.github.io/optimization-manual/pluto/integer_production.html" target="_blank" rel="noopener noreferrer"><img src="https://img.shields.io/badge/open%20in-Pluto.jl-6a5acd?logo=julia&logoColor=white" alt="Open in Pluto" /></a> | <a href="https://mybinder.org/v2/gh/IraitzM/optimization-manual/main?urlpath=lab/tree/examples/rust/notebooks/integer_production.ipynb" target="_blank" rel="noopener noreferrer"><img src="https://mybinder.org/badge_logo.svg" alt="Open in Binder" /></a> |
| Uncertain demand | <a href="https://molab.marimo.io/github/IraitzM/optimization-manual/blob/main/examples/python/notebooks/uncertain_demand.py" target="_blank" rel="noopener noreferrer"><img src="https://marimo.io/molab-shield.svg" alt="Open in molab" /></a> | <a href="https://iraitzm.github.io/optimization-manual/pluto/uncertain_demand.html" target="_blank" rel="noopener noreferrer"><img src="https://img.shields.io/badge/open%20in-Pluto.jl-6a5acd?logo=julia&logoColor=white" alt="Open in Pluto" /></a> | <a href="https://mybinder.org/v2/gh/IraitzM/optimization-manual/main?urlpath=lab/tree/examples/rust/notebooks/uncertain_demand.ipynb" target="_blank" rel="noopener noreferrer"><img src="https://mybinder.org/badge_logo.svg" alt="Open in Binder" /></a> |
| Heuristic scheduling | <a href="https://molab.marimo.io/github/IraitzM/optimization-manual/blob/main/examples/python/notebooks/heuristic_schedule.py" target="_blank" rel="noopener noreferrer"><img src="https://marimo.io/molab-shield.svg" alt="Open in molab" /></a> | — | — |
| Multi-objective epsilon | <a href="https://molab.marimo.io/github/IraitzM/optimization-manual/blob/main/examples/python/notebooks/multiobjective_epsilon.py" target="_blank" rel="noopener noreferrer"><img src="https://marimo.io/molab-shield.svg" alt="Open in molab" /></a> | <a href="https://iraitzm.github.io/optimization-manual/pluto/multiobjective_epsilon.html" target="_blank" rel="noopener noreferrer"><img src="https://img.shields.io/badge/open%20in-Pluto.jl-6a5acd?logo=julia&logoColor=white" alt="Open in Pluto" /></a> | <a href="https://mybinder.org/v2/gh/IraitzM/optimization-manual/main?urlpath=lab/tree/examples/rust/notebooks/multiobjective_epsilon.ipynb" target="_blank" rel="noopener noreferrer"><img src="https://mybinder.org/badge_logo.svg" alt="Open in Binder" /></a> |
| NSGA-II trade-off | <a href="https://molab.marimo.io/github/IraitzM/optimization-manual/blob/main/examples/python/notebooks/multiobjective_nsga2.py" target="_blank" rel="noopener noreferrer"><img src="https://marimo.io/molab-shield.svg" alt="Open in molab" /></a> | — | — |
| Network SDP | <a href="https://molab.marimo.io/github/IraitzM/optimization-manual/blob/main/examples/python/notebooks/network_sdp.py" target="_blank" rel="noopener noreferrer"><img src="https://marimo.io/molab-shield.svg" alt="Open in molab" /></a> | <a href="https://iraitzm.github.io/optimization-manual/pluto/network_sdp.html" target="_blank" rel="noopener noreferrer"><img src="https://img.shields.io/badge/open%20in-Pluto.jl-6a5acd?logo=julia&logoColor=white" alt="Open in Pluto" /></a> | <a href="https://mybinder.org/v2/gh/IraitzM/optimization-manual/main?urlpath=lab/tree/examples/rust/notebooks/network_sdp.ipynb" target="_blank" rel="noopener noreferrer"><img src="https://mybinder.org/badge_logo.svg" alt="Open in Binder" /></a> |
| Linear regression | <a href="https://molab.marimo.io/github/IraitzM/optimization-manual/blob/main/examples/python/notebooks/linear_regression.py" target="_blank" rel="noopener noreferrer"><img src="https://marimo.io/molab-shield.svg" alt="Open in molab" /></a> | <a href="https://iraitzm.github.io/optimization-manual/pluto/linear_regression.html" target="_blank" rel="noopener noreferrer"><img src="https://img.shields.io/badge/open%20in-Pluto.jl-6a5acd?logo=julia&logoColor=white" alt="Open in Pluto" /></a> | <a href="https://mybinder.org/v2/gh/IraitzM/optimization-manual/main?urlpath=lab/tree/examples/rust/notebooks/linear_regression.ipynb" target="_blank" rel="noopener noreferrer"><img src="https://mybinder.org/badge_logo.svg" alt="Open in Binder" /></a> |
| Distribution case | <a href="https://molab.marimo.io/github/IraitzM/optimization-manual/blob/main/examples/python/notebooks/distribution_case.py" target="_blank" rel="noopener noreferrer"><img src="https://marimo.io/molab-shield.svg" alt="Open in molab" /></a> | <a href="https://iraitzm.github.io/optimization-manual/pluto/distribution_case.html" target="_blank" rel="noopener noreferrer"><img src="https://img.shields.io/badge/open%20in-Pluto.jl-6a5acd?logo=julia&logoColor=white" alt="Open in Pluto" /></a> | <a href="https://mybinder.org/v2/gh/IraitzM/optimization-manual/main?urlpath=lab/tree/examples/rust/notebooks/distribution_case.ipynb" target="_blank" rel="noopener noreferrer"><img src="https://mybinder.org/badge_logo.svg" alt="Open in Binder" /></a> |

The generated notebooks live in `examples/*/notebooks/` and are checked against
the source scripts by `python3 scripts/build_notebooks.py --check`. Regenerate
them after editing an example with:

```sh
python3 scripts/build_notebooks.py
```

The Pluto HTML exports are generated during publishing with
`julia scripts/export_pluto.jl`; to preview them locally after `quarto render`,
run `julia scripts/export_pluto.jl _book/pluto .pluto_cache`. Binder builds its
environment from [`binder/Dockerfile`](binder/Dockerfile); the first launch
after a repository change builds the image, and the first Rust run in a fresh
session compiles the Oximo dependencies from the vendored crates, so allow
several minutes the first time on Binder's single CPU.

### Regenerate the example figures

Most figures in `assets/figures/` are generated by one script and saved as
SVGs: the Pareto, scheduling, distribution, regression, and LP figures use
the Python examples' results, and the conceptual figures (convexity, LP
outcomes, KKT geometry, integer lattice, two-stage cost, weighted sums, SDP
connectivity) are computed alongside them. The simplex, branch-and-bound,
double-well, and unit-disk figures are hand-drawn SVGs. After setting up the
Python environment below, run:

```sh
uv run --locked --project examples/python python examples/python/plot_examples.py
```

The script runs the seeded heuristic and multi-objective examples and the
HiGHS models; it also uses the regression example's training history.
Use `--output-dir PATH` to write the figures elsewhere. Quarto uses the
checked-in figures and does not run this script during a book render.

## Run the first example

Prefer the browser? Use the links in
[Run examples in your browser](#run-examples-in-your-browser) above. Otherwise,
all commands below are run from the repository root. The expected optimum is
4 units of A, 2 units of B, and a profit of 16.

### Julia

Requires Julia 1.13 or later. The included manifest was generated with Julia
1.13:

```sh
julia --project=examples/julia -e 'using Pkg; Pkg.instantiate()'
julia --project=examples/julia examples/julia/resource_allocation.jl
```

### Python

Requires Python 3.10 or later and [uv](https://docs.astral.sh/uv/):

```sh
uv sync --locked --project examples/python
uv run --locked --project examples/python python examples/python/resource_allocation.py
```

### Rust

Requires Rust and Cargo, CMake, a C/C++ compiler, and libclang to build the
bundled HiGHS backend and its bindings:

```sh
cargo run --manifest-path examples/rust/Cargo.toml --locked
```

See the [worked example](parts/linear/resource-allocation.qmd) for the model,
the interpretation, and links to each implementation.

After setting up all three environments, run the cross-language checks with
`python3 -m unittest discover -s tests`.

The [quadratic](parts/quadratic/targets.qmd) and
[mixed-integer](parts/integer/setup.qmd) chapters include commands for their
examples using the same environments. The
[nonlinear chapter](parts/nonlinear/local-minima.qmd) uses Optim.jl, SciPy,
and Oximo's optional POUNCE backend; its Rust command enables the `nonlinear`
feature. The full cross-language test suite builds that feature as well.
The [uncertain demand example](parts/uncertainty/two-stage.qmd) uses the
existing HiGHS environments.
The [heuristic](parts/heuristics/genetic-scheduling.qmd) and
[multi-objective](parts/multiobjective/energy-mix.qmd) chapters include
pymoo examples in Python; the latter also has exact comparisons in all three
languages.
The [SDP chapter](parts/sdp/network-connectivity.qmd) uses Clarabel and the
Rust example enables the optional `sdp` feature, which builds OpenBLAS and
requires C and Fortran compilers. The full test suite also builds this feature.
The [reading list](references.qmd) includes MOSEK modeling and academic-license
references; MOSEK is not required or tested by the current examples.
The [machine-learning chapter](parts/ml/gradient-descent.qmd) uses a small
gradient-descent example without requiring an ML framework.
