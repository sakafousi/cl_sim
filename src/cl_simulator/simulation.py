"""Monte Carlo simulation engine."""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple

from .config import GD_MARGINS, GD_MARGIN_WEIGHTS, RNG_SEED


def sample_gd_margin(rng: np.random.Generator) -> int:
    """
    Sample goal difference margin for a match result.
    
    Returns 1, 2, or 3 with probabilities 0.48, 0.30, 0.22 respectively.
    
    Args:
        rng: Random number generator
        
    Returns:
        Goal difference margin (1, 2, or 3)
    """
    return int(rng.choice(GD_MARGINS, p=GD_MARGIN_WEIGHTS))


def simulate_match(match: pd.Series, rng: np.random.Generator) -> Tuple[str, int]:
    """
    Simulate a single match outcome.
    
    Args:
        match: Match data with pH, pD, pA probabilities
        rng: Random number generator
        
    Returns:
        Tuple of (outcome: 'H', 'D', or 'A', goal_margin: int)
    """
    outcome = rng.choice(["H", "D", "A"], p=[match["pH"], match["pD"], match["pA"]])
    
    if outcome == "D":
        goal_margin = 0
    else:
        goal_margin = sample_gd_margin(rng)
    
    return outcome, goal_margin


def run_simulation(
    teams: List[str],
    current_points: Dict[str, int],
    current_gd: Dict[str, int],
    match_df: pd.DataFrame,
    n_sims: int,
    rng_seed: int = RNG_SEED
) -> Tuple[Dict[str, np.ndarray], Dict[str, List[int]]]:
    """
    Run Monte Carlo simulation for Champions League group stage.
    
    Args:
        teams: List of team names
        current_points: Dictionary of current points per team
        current_gd: Dictionary of current goal difference per team
        match_df: DataFrame with match fixtures and probabilities
        n_sims: Number of simulations to run
        rng_seed: Random seed for reproducibility
        
    Returns:
        Tuple of (position_counts dict, final_points_per_team dict)
    """
    n_teams = len(teams)
    rng = np.random.default_rng(rng_seed)
    
    # Initialize counters
    pos_counts = {team: np.zeros(n_teams, dtype=np.int64) for team in teams}
    final_points_per_team = {team: [] for team in teams}
    
    for _ in range(n_sims):
        pts = current_points.copy()
        gd = current_gd.copy()
        
        # Simulate all matches
        for _, m in match_df.iterrows():
            outcome, goal_margin = simulate_match(m, rng)
            home = m["home"]
            away = m["away"]
            
            if outcome == "H":
                pts[home] += 3
                gd[home] += goal_margin
                gd[away] -= goal_margin
            elif outcome == "A":
                pts[away] += 3
                gd[away] += goal_margin
                gd[home] -= goal_margin
            else:  # draw
                pts[home] += 1
                pts[away] += 1
                # Goal difference unchanged for draws
        
        # Calculate ranking (by points, then goal difference)
        ranking = sorted(
            teams,
            key=lambda t: (pts[t], gd[t]),
            reverse=True
        )
        
        # Record results
        for pos, team in enumerate(ranking):
            pos_counts[team][pos] += 1
            final_points_per_team[team].append(pts[team])
    
    return pos_counts, final_points_per_team
