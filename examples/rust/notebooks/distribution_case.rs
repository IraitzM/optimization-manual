// %% [markdown]
// # Distribution case
//
// Runnable example for the Optimization Manual.

// %%
// :dep oximo = { version = "0.9", features = ["highs"] }

// %%
use oximo::prelude::*;
use oximo::solvers::Highs;
use std::io;

const WAREHOUSES: [&str; 2] = ["A", "B"];
const STORES: [&str; 3] = ["north", "central", "south"];
const COST: [[f64; 3]; 2] = [[1.0, 3.0, 6.0], [5.0, 2.0, 1.0]];
const DEMAND: [f64; 3] = [4.0, 6.0, 5.0];
const PENALTY: [f64; 3] = [20.0, 12.0, 8.0];

fn solve_case(name: &str, capacity: [f64; 2]) -> Result<(), Box<dyn std::error::Error>> {
    let model = Model::<Highs>::new("distribution");
    variable!(model, shipment[i in 0..2, j in 0..3] >= 0.0);
    variable!(model, shortage[j in 0..3] >= 0.0);
    constraint!(model, supply[i in 0..2],
        sum!(shipment[i, j] for j in 0..3) <= capacity[i]);
    constraint!(model, balance[j in 0..3],
        sum!(shipment[i, j] for i in 0..2) + shortage[j] == DEMAND[j]);
    objective!(
        model,
        Min,
        sum!(COST[i][j] * shipment[i, j] for i in 0..2, j in 0..3)
            + sum!(PENALTY[j] * shortage[j] for j in 0..3)
    );

    let result = model.solve(&HighsOptions::default())?;
    if result.termination != TerminationStatus::Optimal {
        return Err(format!(
            "Solver did not find an optimal solution: {:?}",
            result.termination
        )
        .into());
    }
    let missing = || io::Error::other("Missing solution value");
    println!(
        "scenario={name} total_cost={}",
        result.objective().ok_or_else(missing)?
    );
    for (i, warehouse) in WAREHOUSES.iter().enumerate() {
        for (j, store) in STORES.iter().enumerate() {
            let amount = result.value_of(shipment[(i, j)])?.ok_or_else(missing)?;
            println!("scenario={name} warehouse={warehouse} store={store} shipment={amount}");
        }
    }
    for (j, store) in STORES.iter().enumerate() {
        let amount = result.value_of(shortage[j])?.ok_or_else(missing)?;
        println!("scenario={name} store={store} shortage={amount}");
    }
    Ok(())
}

fn run() -> Result<(), Box<dyn std::error::Error>> {
    solve_case("normal", [8.0, 7.0])?;
    solve_case("disrupted", [7.0, 7.0])?;
    Ok(())
}

run().unwrap();

