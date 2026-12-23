const TRAIN = [(-2.0, -3.0), (-1.0, -1.0), (0.0, 1.0), (1.0, 3.0), (2.0, 5.0)]
const HOLDOUT = [(3.0, 7.0)]

function loss_and_gradient(data, weight, bias)
    errors = [weight * x + bias - y for (x, y) in data]
    loss = sum(error^2 for error in errors) / length(data)
    grad_weight = 2 * sum(error * x for ((x, _), error) in zip(data, errors)) / length(data)
    grad_bias = 2 * sum(errors) / length(data)
    return loss, grad_weight, grad_bias
end

function main()
    weight, bias = 0.0, 0.0
    initial_loss, initial_grad_weight, initial_grad_bias = loss_and_gradient(TRAIN, weight, bias)
    for _ in 1:100
        _, grad_weight, grad_bias = loss_and_gradient(TRAIN, weight, bias)
        weight -= 0.1 * grad_weight
        bias -= 0.1 * grad_bias
    end
    train_loss, _, _ = loss_and_gradient(TRAIN, weight, bias)
    holdout_loss, _, _ = loss_and_gradient(HOLDOUT, weight, bias)
    println("initial_loss=$initial_loss initial_grad_weight=$initial_grad_weight " *
            "initial_grad_bias=$initial_grad_bias weight=$weight bias=$bias " *
            "train_loss=$train_loss holdout_loss=$holdout_loss")
end

main()
