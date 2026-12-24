// %% [markdown]
// # Resource allocation
//
// Runnable example for the Optimization Manual.

// %%
// :dep oximo = { version = "0.9", features = ["highs"] }

// %%
use oximo::prelude::*;
use oximo::solvers::Highs;
use std::io;

fn run() -> Result<(), Box<dyn std::error::Error>> {
    let model = Model::<Highs>::new("resource_allocation");
    variable!(model, x >= 0.0);
    variable!(model, y >= 0.0);
    constraint!(model, labor, 2.0 * x + y <= 10.0);
    constraint!(model, material, x + 2.0 * y <= 8.0);
    objective!(model, Max, 3.0 * x + 2.0 * y);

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
    let profit = result
        .objective()
        .ok_or_else(|| io::Error::other("Missing objective value"))?;
    println!("A: {a}");
    println!("B: {b}");
    println!("Profit: {profit}");
    Ok(())
}

run().unwrap();

