// %% [markdown]
// # Integer production
//
// Runnable example for the Optimization Manual.

// %%
// :dep oximo = { version = "0.9", features = ["highs"] }

// %%
use oximo::prelude::*;
use oximo::solvers::Highs;
use std::io;

fn run() -> Result<(), Box<dyn std::error::Error>> {
    let model = Model::<Highs>::new("integer_production");
    variable!(model, x >= 0.0, Int);
    variable!(model, y >= 0.0, Int);
    variable!(model, active, Bin);
    constraint!(model, labor, 2.0 * x + y <= 10.0);
    constraint!(model, material, x + 2.0 * y <= 8.0);
    constraint!(model, activation, y <= 4.0 * active);
    objective!(model, Max, 3.0 * x + 2.0 * y - 1.5 * active);

    let result = model.solve(&HighsOptions::default())?;
    if result.termination != TerminationStatus::Optimal {
        return Err(format!(
            "Solver did not find an optimal solution: {:?}",
            result.termination
        )
        .into());
    }

    let a = result
        .value_of(x)?
        .ok_or_else(|| io::Error::other("Missing A value"))?;
    let b = result
        .value_of(y)?
        .ok_or_else(|| io::Error::other("Missing B value"))?;
    let active_value = result
        .value_of(active)?
        .ok_or_else(|| io::Error::other("Missing activation value"))?;
    let profit = result
        .objective()
        .ok_or_else(|| io::Error::other("Missing objective value"))?;
    println!("A: {a}");
    println!("B: {b}");
    println!("Active: {active_value}");
    println!("Profit: {profit}");
    Ok(())
}

run().unwrap();

