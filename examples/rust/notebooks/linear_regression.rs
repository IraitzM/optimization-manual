// %% [markdown]
// # Linear regression
//
// Runnable example for the Optimization Manual.

// %%
const TRAIN: [(f64, f64); 5] = [
    (-2.0, -3.0),
    (-1.0, -1.0),
    (0.0, 1.0),
    (1.0, 3.0),
    (2.0, 5.0),
];
const HOLDOUT: [(f64, f64); 1] = [(3.0, 7.0)];

fn loss_and_gradient(data: &[(f64, f64)], weight: f64, bias: f64) -> (f64, f64, f64) {
    let (mut loss, mut grad_weight, mut grad_bias) = (0.0, 0.0, 0.0);
    for &(x, y) in data {
        let error = weight * x + bias - y;
        loss += error * error;
        grad_weight += 2.0 * error * x;
        grad_bias += 2.0 * error;
    }
    let count = data.len() as f64;
    (loss / count, grad_weight / count, grad_bias / count)
}

fn run() {
    let (mut weight, mut bias) = (0.0, 0.0);
    let (initial_loss, initial_grad_weight, initial_grad_bias) =
        loss_and_gradient(&TRAIN, weight, bias);
    for _ in 0..100 {
        let (_, grad_weight, grad_bias) = loss_and_gradient(&TRAIN, weight, bias);
        weight -= 0.1 * grad_weight;
        bias -= 0.1 * grad_bias;
    }
    let (train_loss, _, _) = loss_and_gradient(&TRAIN, weight, bias);
    let (holdout_loss, _, _) = loss_and_gradient(&HOLDOUT, weight, bias);
    println!(
        "initial_loss={initial_loss} initial_grad_weight={initial_grad_weight} \
         initial_grad_bias={initial_grad_bias} weight={weight} bias={bias} \
         train_loss={train_loss} holdout_loss={holdout_loss}"
    );
}

run();

