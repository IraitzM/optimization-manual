# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "marimo",
#     "scipy>=1.15,<2",
# ]
# ///
import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    from scipy.optimize import minimize


    def objective(v):
        x = v[0]
        return (x**2 - 1) ** 2 + 0.1 * x


    def gradient(v):
        x = v[0]
        return [4 * x * (x**2 - 1) + 0.1]


    for start in (-1.5, 1.5):
        result = minimize(objective, [start], jac=gradient, method="BFGS")
        if not result.success:
            raise RuntimeError(f"Optimizer did not converge for start {start}: {result.message}")
        x = result.x[0]
        print(f"start={start} x={x} f={result.fun} grad={gradient([x])[0]}")
    return


if __name__ == "__main__":
    app.run()
