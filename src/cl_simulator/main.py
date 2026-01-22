"""Main entry point for the Champions League simulation."""

from .config import N_SIMS
from .data_loader import load_current_points, load_fixtures
from .simulation import run_simulation
from .analysis import (
    calculate_probabilities,
    save_results,
    create_heatmap,
    create_qualification_chart,
    create_histograms
)
import numpy as np


def main():
    """Run the complete simulation pipeline."""
    # Load data
    print("Loading data...")
    teams, current_points, current_gd = load_current_points()
    match_df = load_fixtures()
    
    # Run simulation
    print(f"Running {N_SIMS:,} Monte Carlo simulations...")
    pos_counts, final_points_per_team = run_simulation(
        teams, current_points, current_gd, match_df, N_SIMS
    )
    
    # Calculate probabilities
    print("Calculating probabilities...")
    pos_probs, top8_probs, p9_24_probs, p25_36_probs = calculate_probabilities(
        teams, pos_counts, N_SIMS
    )
    
    # Save results
    print("Saving results...")
    save_results(teams, pos_probs, top8_probs, p9_24_probs, p25_36_probs)
    
    # Create visualizations
    print("Creating visualizations...")
    top24_probs = pos_probs[:, :24].sum(axis=1)
    
    # Calculate ordering for charts
    eps = 1e-12
    has_top8 = top8_probs > eps
    idx_top8 = np.where(has_top8)[0]
    idx_rest = np.where(~has_top8)[0]
    idx_top8_sorted = idx_top8[np.argsort(-top8_probs[idx_top8])]
    idx_rest_sorted = idx_rest[np.argsort(-top24_probs[idx_rest])]
    order_idx = np.concatenate([idx_top8_sorted, idx_rest_sorted])
    
    create_heatmap(teams, pos_probs, top8_probs, top24_probs)
    create_qualification_chart(teams, top8_probs, p9_24_probs, order_idx)
    create_histograms(teams, final_points_per_team)
    
    print("\nSimulation complete!")


if __name__ == "__main__":
    main()
