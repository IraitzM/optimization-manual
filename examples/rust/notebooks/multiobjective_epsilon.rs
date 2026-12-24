// %% [markdown]
// # Multi-objective epsilon
//
// Runnable example for the Optimization Manual.

// %%
// :dep oximo = { version = "0.9", features = ["highs"] }

// %%
use oximo::prelude::*;
use oximo::solvers::Highs;
use std::io;

fn run() -> Result<(), Box<dyn std::error::Error>> {
    for cap in [10.0, 6.0, 2.0] {
        let model = Model::<Highs>::new("energy_mix");
        variable!(model, 0.0 <= share <= 1.0);
        constraint!(model, emissions_cap, 10.0 - 8.0 * share <= cap);
        objective!(model, Min, 2.0 + 8.0 * share);
        let result = model.solve(&HighsOptions::default())?;
        if result.termination != TerminationStatus::Optimal {
            return Err(format!(
                "Solver did not find an optimal solution: {:?}",
                result.termination
            )
            .into());
        }
        let x = result
            .value_of(share)?
            .ok_or_else(|| io::Error::other("Missing share"))?;
        let cost = result
            .objective()
            .ok_or_else(|| io::Error::other("Missing objective"))?;
        println!(
            "cap={cap} share={x} cost={cost} emissions={}",
            10.0 - 8.0 * x
        );
    }
    Ok(())
}

run().unwrap();

