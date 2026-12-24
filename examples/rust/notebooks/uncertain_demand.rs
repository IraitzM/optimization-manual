// %% [markdown]
// # Uncertain demand
//
// Runnable example for the Optimization Manual.

// %%
// :dep oximo = { version = "0.9", features = ["highs"] }

// %%
use oximo::prelude::*;
use oximo::solvers::Highs;
use std::io;

const DEMAND: [f64; 2] = [4.0, 12.0];
const PROBABILITY: [f64; 2] = [0.75, 0.25];
const SCENARIOS: [&str; 2] = ["low", "high"];

struct Plan {
    quantity: f64,
    cost: f64,
    shortage: [f64; 2],
    surplus: [f64; 2],
}

fn solve_plan(
    demand: [f64; 2],
    fixed_production: Option<f64>,
) -> Result<Plan, Box<dyn std::error::Error>> {
    let model = Model::<Highs>::new("uncertain_demand");
    variable!(model, production >= 0.0);
    variable!(model, shortage[s in 0..2] >= 0.0);
    variable!(model, surplus[s in 0..2] >= 0.0);
    constraint!(model, balance[s in 0..2], production + shortage[s] - surplus[s] == demand[s]);
    objective!(
        model,
        Min,
        production + sum!(PROBABILITY[s] * (4.0 * shortage[s] + surplus[s]) for s in 0..2)
    );

    if let Some(fixed) = fixed_production {
        constraint!(model, fixed_quantity, production == fixed);
    }
    let result = model.solve(&HighsOptions::default())?;
    if result.termination != TerminationStatus::Optimal {
        return Err(format!(
            "Solver did not find an optimal solution: {:?}",
            result.termination
        )
        .into());
    }
    let missing = || io::Error::other("Missing solution value");
    Ok(Plan {
        quantity: result.value_of(production)?.ok_or_else(missing)?,
        cost: result.objective().ok_or_else(missing)?,
        shortage: [
            result.value_of(shortage[0])?.ok_or_else(missing)?,
            result.value_of(shortage[1])?.ok_or_else(missing)?,
        ],
        surplus: [
            result.value_of(surplus[0])?.ok_or_else(missing)?,
            result.value_of(surplus[1])?.ok_or_else(missing)?,
        ],
    })
}

fn run() -> Result<(), Box<dyn std::error::Error>> {
    let stochastic = solve_plan(DEMAND, None)?;
    let mean_demand: f64 = DEMAND.iter().zip(PROBABILITY).map(|(d, p)| d * p).sum();
    let mean_plan = solve_plan([mean_demand; 2], None)?;
    let mean_evaluated = solve_plan(DEMAND, Some(mean_plan.quantity))?;

    for (name, plan) in [("stochastic", stochastic), ("mean_demand", mean_evaluated)] {
        println!(
            "policy={name} quantity={} expected_cost={}",
            plan.quantity, plan.cost
        );
        for (s, scenario) in SCENARIOS.iter().enumerate() {
            println!(
                "policy={name} scenario={scenario} shortage={} surplus={}",
                plan.shortage[s], plan.surplus[s]
            );
        }
    }
    Ok(())
}

run().unwrap();

