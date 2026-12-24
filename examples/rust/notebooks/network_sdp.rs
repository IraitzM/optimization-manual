// %% [markdown]
// # Network SDP
//
// Runnable example for the Optimization Manual.

// %%
// :dep oximo = { version = "0.9", features = ["clarabel-sdp-openblas"] }

// %%
use oximo::prelude::*;
use oximo::solvers::Clarabel;
use std::io;

fn run() -> Result<(), Box<dyn std::error::Error>> {
    let model = Model::<Clarabel>::new("network_sdp");
    variable!(model, x >= 0.0);
    variable!(model, y >= 0.0);
    variable!(model, t);
    constraint!(model, budget, x + y <= 1.0);

    let off_diagonal = 3.0_f64.sqrt() / 2.0 * (x - y);
    let matrix = SymmetricMatrix::from_upper_triangle(
        2,
        [2.0 + (x + y) / 2.0 - t, off_diagonal, 1.5 * (x + y) - t],
    );
    psd_constraint!(model, connectivity_bound, &matrix);
    objective!(model, Max, t);

    let result = model.solve(&ClarabelOptions::default())?;
    if result.termination != TerminationStatus::Optimal {
        return Err(format!("SDP did not solve to optimality: {:?}", result.termination).into());
    }
    let missing = || io::Error::other("Missing solution value");
    let x_value = result.value_of(x)?.ok_or_else(missing)?;
    let y_value = result.value_of(y)?.ok_or_else(missing)?;
    let bound = result.value_of(t)?.ok_or_else(missing)?;

    let a = 2.0 + (x_value + y_value) / 2.0;
    let b = 3.0_f64.sqrt() / 2.0 * (x_value - y_value);
    let d = 1.5 * (x_value + y_value);
    let connectivity = (a + d - ((a - d).powi(2) + 4.0 * b.powi(2)).sqrt()) / 2.0;
    println!("x={x_value} y={y_value} bound={bound} connectivity={connectivity}");
    Ok(())
}

run().unwrap();

