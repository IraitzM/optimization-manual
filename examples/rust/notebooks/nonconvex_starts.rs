// %% [markdown]
// # Nonconvex starts
//
// Runnable example for the Optimization Manual.

// %%
// :dep oximo = { version = "0.9", features = ["pounce"] }

// %%
use oximo::prelude::*;
use oximo::solvers::Pounce;
use std::io;

fn run() -> Result<(), Box<dyn std::error::Error>> {
    for start in [-1.5, 1.5] {
        let model = Model::<Pounce>::new("nonconvex_starts");
        variable!(model, x, initial = start);
        objective!(model, Min, (x.powi(2) - 1.0).powi(2) + 0.1 * x);

        let result = model.solve(&PounceOptions::default().tol(1e-5))?;
        if !matches!(
            result.termination,
            TerminationStatus::Optimal | TerminationStatus::LocallyOptimal
        ) {
            return Err(format!(
                "Optimizer did not converge for start {start}: {:?}",
                result.termination
            )
            .into());
        }

        let value = result
            .value_of(x)?
            .ok_or_else(|| io::Error::other("Missing x value"))?;
        let objective = result
            .objective()
            .ok_or_else(|| io::Error::other("Missing objective value"))?;
        let grad = 4.0 * value * (value.powi(2) - 1.0) + 0.1;
        println!(
            "start={start} x={value} f={objective} grad={grad} status={:?}",
            result.termination
        );
    }
    Ok(())
}

run().unwrap();

