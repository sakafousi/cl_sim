"""Analysis and visualization utilities."""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import re
import unicodedata
from pathlib import Path
from typing import Dict, List, Tuple

from .config import (
    TOP_8_THRESHOLD,
    TOP_24_THRESHOLD,
    TOP_36_THRESHOLD,
    OUTPUT_EXCEL,
    HEATMAP_PNG,
    QUAL_PNG,
    HIST_DIR
)


def safe_filename(team: str) -> str:
    """
    Convert team name to a safe filename.
    
    Args:
        team: Team name string
        
    Returns:
        Safe filename string
    """
    # Replace non-breaking space
    team = team.replace("\xa0", " ")
    
    # Normalize unicode (e.g., Bodø → Bodo)
    team = unicodedata.normalize("NFKD", team)
    team = "".join(ch for ch in team if not unicodedata.combining(ch))
    
    # Replace invalid filename characters
    team = re.sub(r'[\\/:\*\?"<>|]', "_", team)
    
    # Collapse whitespace
    team = re.sub(r"\s+", " ", team).strip()
    
    return team


def calculate_probabilities(
    teams: List[str],
    pos_counts: Dict[str, np.ndarray],
    n_sims: int
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    Calculate position probabilities from simulation results.
    
    Args:
        teams: List of team names
        pos_counts: Dictionary of position counts per team
        n_sims: Number of simulations run
        
    Returns:
        Tuple of (pos_probs matrix, top8_probs, p9_24_probs, p25_36_probs)
    """
    n_teams = len(teams)
    pos_matrix = np.vstack([pos_counts[team] for team in teams])
    pos_probs = pos_matrix / n_sims
    
    top8_probs = pos_probs[:, :TOP_8_THRESHOLD].sum(axis=1)
    p9_24_probs = pos_probs[:, TOP_8_THRESHOLD:TOP_24_THRESHOLD].sum(axis=1)
    p25_36_probs = pos_probs[:, TOP_24_THRESHOLD:].sum(axis=1)
    
    return pos_probs, top8_probs, p9_24_probs, p25_36_probs


def save_results(
    teams: List[str],
    pos_probs: np.ndarray,
    top8_probs: np.ndarray,
    p9_24_probs: np.ndarray,
    p25_36_probs: np.ndarray
) -> None:
    """
    Save simulation results to Excel file.
    
    Args:
        teams: List of team names
        pos_probs: Position probability matrix
        top8_probs: Top-8 qualification probabilities
        p9_24_probs: Positions 9-24 probabilities
        p25_36_probs: Positions 25-36 probabilities
    """
    n_teams = len(teams)
    
    # Create position probabilities DataFrame
    pos_df = pd.DataFrame(
        pos_probs,
        index=teams,
        columns=[f"{i+1}η θέση" for i in range(n_teams)]
    )
    
    # Create qualification odds DataFrame
    qual_df = pd.DataFrame({
        "Squad": teams,
        "Prob Top-8": top8_probs,
        "Prob 9-24": p9_24_probs,
        "Prob 25-36": p25_36_probs
    }).set_index("Squad")
    
    # Save to Excel
    with pd.ExcelWriter(OUTPUT_EXCEL) as writer:
        pos_df.to_excel(writer, sheet_name="Position probabilities")
        qual_df.to_excel(writer, sheet_name="Qualification odds")
    
    print(f"Αποθηκεύτηκε το Excel: {OUTPUT_EXCEL}")


def create_heatmap(
    teams: List[str],
    pos_probs: np.ndarray,
    top8_probs: np.ndarray,
    top24_probs: np.ndarray
) -> None:
    """
    Create and save position probability heatmap.
    
    Args:
        teams: List of team names
        pos_probs: Position probability matrix
        top8_probs: Top-8 qualification probabilities
        top24_probs: Top-24 qualification probabilities
    """
    eps = 1e-12
    n_teams = len(teams)
    
    has_top8 = top8_probs > eps
    idx_top8 = np.where(has_top8)[0]
    idx_rest = np.where(~has_top8)[0]
    
    # Sort teams: Top-8 candidates by Top-8 prob, others by Top-24 prob
    idx_top8_sorted = idx_top8[np.argsort(-top8_probs[idx_top8])]
    idx_rest_sorted = idx_rest[np.argsort(-top24_probs[idx_rest])]
    order_idx = np.concatenate([idx_top8_sorted, idx_rest_sorted])
    
    ordered_teams = [teams[i] for i in order_idx]
    ordered_matrix = pos_probs[order_idx, :]
    
    plt.figure(figsize=(10, 12))
    plt.imshow(ordered_matrix, aspect="auto", origin="upper")
    plt.colorbar(label="Probability")
    plt.yticks(ticks=np.arange(n_teams), labels=ordered_teams)
    plt.xticks(ticks=np.arange(n_teams), labels=[str(i+1) for i in range(n_teams)])
    plt.xlabel("Τελική θέση")
    plt.ylabel("Ομάδα")
    plt.title("Κατανομή Πιθανοτήτων Τελικής Θέσης (ταξινόμηση κατά P(Top24))")
    plt.tight_layout()
    plt.savefig(HEATMAP_PNG, dpi=300)
    plt.close()
    
    print(f"Αποθηκεύτηκε heatmap: {HEATMAP_PNG}")


def create_qualification_chart(
    teams: List[str],
    top8_probs: np.ndarray,
    p9_24_probs: np.ndarray,
    order_idx: np.ndarray
) -> None:
    """
    Create and save qualification odds bar chart.
    
    Args:
        teams: List of team names
        top8_probs: Top-8 qualification probabilities
        p9_24_probs: Positions 9-24 probabilities
        order_idx: Index array for team ordering
    """
    n_teams = len(teams)
    
    ordered_top8 = top8_probs[order_idx]
    ordered_p9_24 = p9_24_probs[order_idx]
    ordered_teams = [teams[i] for i in order_idx]
    
    x = np.arange(n_teams)
    
    plt.figure(figsize=(12, 6))
    plt.bar(x, ordered_top8, label="Top-8")
    plt.bar(x, ordered_p9_24, bottom=ordered_top8, label="9-24")
    
    plt.xticks(x, ordered_teams, rotation=90)
    plt.ylabel("Πιθανότητα")
    plt.title("Qualification odds (ταξινόμηση κατά P(Top24))")
    plt.legend()
    plt.tight_layout()
    plt.savefig(QUAL_PNG, dpi=300)
    plt.close()
    
    print(f"Αποθηκεύτηκε qualification chart: {QUAL_PNG}")


def create_histograms(
    teams: List[str],
    final_points_per_team: Dict[str, List[int]]
) -> None:
    """
    Create and save histograms of final points for each team.
    
    Args:
        teams: List of team names
        final_points_per_team: Dictionary of final points lists per team
    """
    for team in teams:
        pts_arr = np.array(final_points_per_team[team])
        plt.figure(figsize=(6, 4))
        plt.hist(
            pts_arr,
            bins=range(int(pts_arr.min()), int(pts_arr.max()) + 2),
            density=True
        )
        plt.xlabel("Τελικοί βαθμοί")
        plt.ylabel("Πυκνότητα πιθανοτήτων")
        plt.title(f"Κατανομή τελικών βαθμών – {team}")
        plt.tight_layout()
        
        safe_name = safe_filename(team)
        fname = HIST_DIR / f"{safe_name}_hist.png"
        plt.savefig(fname, dpi=200)
        plt.close()
    
    print(f"Αποθηκεύτηκαν histograms στο φάκελο: {HIST_DIR}")
