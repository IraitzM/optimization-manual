# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "marimo",
# ]
# ///
import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    TRAIN = [(-2.0, -3.0), (-1.0, -1.0), (0.0, 1.0), (1.0, 3.0), (2.0, 5.0)]
    HOLDOUT = [(3.0, 7.0)]


    def loss_and_gradient(data, weight, bias):
        errors = [weight * x + bias - y for x, y in data]
        loss = sum(error**2 for error in errors) / len(data)
        grad_weight = 2 * sum(error * x for (x, _), error in zip(data, errors)) / len(data)
        grad_bias = 2 * sum(errors) / len(data)
        return loss, grad_weight, grad_bias


    def training_history():
        weight, bias = 0.0, 0.0
        history = [(weight, bias, loss_and_gradient(TRAIN, weight, bias)[0])]
        for _ in range(100):
            _, grad_weight, grad_bias = loss_and_gradient(TRAIN, weight, bias)
            weight -= 0.1 * grad_weight
            bias -= 0.1 * grad_bias
            history.append((weight, bias, loss_and_gradient(TRAIN, weight, bias)[0]))
        return history


    def main():
        initial_loss, initial_grad_weight, initial_grad_bias = loss_and_gradient(
            TRAIN, 0.0, 0.0
        )
        weight, bias, train_loss = training_history()[-1]
        holdout_loss, _, _ = loss_and_gradient(HOLDOUT, weight, bias)
        print(
            f"initial_loss={initial_loss} initial_grad_weight={initial_grad_weight} "
            f"initial_grad_bias={initial_grad_bias} weight={weight} bias={bias} "
            f"train_loss={train_loss} holdout_loss={holdout_loss}"
        )


    main()
    return


if __name__ == "__main__":
    app.run()
