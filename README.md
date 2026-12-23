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

### Regenerate the example figures

The Pareto, scheduling, distribution, regression, and LP objective figures
are generated from the Python examples and saved as SVGs. After setting up the
Python environment below, run:

```sh
uv run --locked --project examples/python python examples/python/plot_examples.py
```

The script runs the seeded heuristic and multi-objective examples and the
HiGHS models; it also uses the regression example's training history.
Use `--output-dir PATH` to write the figures elsewhere. Quarto uses the
checked-in figures and does not run this script during a book render.

## Run the first example

All commands below are run from the repository root. The expected optimum is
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
