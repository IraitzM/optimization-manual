# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "marimo",
#     "pymoo>=0.6.1,<0.7",
# ]
# ///
import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    from pymoo.algorithms.moo.nsga2 import NSGA2
    from pymoo.core.problem import ElementwiseProblem
    from pymoo.optimize import minimize


    class EnergyMix(ElementwiseProblem):
        def __init__(self):
            super().__init__(n_var=1, n_obj=2, xl=0.0, xu=1.0)

        def _evaluate(self, x, out, *args, **kwargs):
            share = x[0]
            out["F"] = [2 + 8 * share, 10 - 8 * share]


    result = minimize(EnergyMix(), NSGA2(pop_size=40), ("n_gen", 50), seed=7)
    if result.X is None or result.F is None:
        raise RuntimeError("NSGA-II did not return a solution set")

    print(f"count={len(result.X)} evaluations={result.algorithm.evaluator.n_eval} seed=7")
    for x, objectives in sorted(zip(result.X, result.F), key=lambda point: point[0][0]):
        print(f"share={x[0]} cost={objectives[0]} emissions={objectives[1]}")
    return


if __name__ == "__main__":
    app.run()
