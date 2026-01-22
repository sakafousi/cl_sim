"""Data loading utilities."""

import pandas as pd
from pathlib import Path
from typing import Dict, List, Tuple

from .config import FIXTURES_FILE, CURRENT_FILE


def load_current_points(file_path: Path = None) -> Tuple[List[str], Dict[str, int], Dict[str, int]]:
    """
    Load current points and goal differences from Excel file.
    
    Args:
        file_path: Path to the Excel file. If None, uses default from config.
        
    Returns:
        Tuple of (teams list, current_points dict, current_gd dict)
    """
    if file_path is None:
        file_path = CURRENT_FILE
    
    current = pd.read_excel(file_path)
    teams = current["Squad"].tolist()
    current_points = dict(zip(current["Squad"], current["current points"]))
    current_gd = dict(zip(current["Squad"], current["goal diff"]))
    
    return teams, current_points, current_gd


def load_fixtures(file_path: Path = None) -> pd.DataFrame:
    """
    Load match fixtures and probabilities from Excel file.
    
    Args:
        file_path: Path to the Excel file. If None, uses default from config.
        
    Returns:
        DataFrame with match information including home, away, and probabilities
    """
    if file_path is None:
        file_path = FIXTURES_FILE
    
    fixtures = pd.read_excel(file_path)
    matches = []
    
    for _, row in fixtures.iterrows():
        squad = row["Squad"]
        
        for g in [6, 7, 8]:
            opp = row.get(f"game {g}", None)
            win_col = f"game {g} win %"
            draw_col = f"game {g} draw%"
            
            # Skip if no opponent
            if pd.isna(opp) or opp == 0 or opp == "0":
                continue
            
            # Skip if probabilities are missing
            if win_col not in row or draw_col not in row:
                continue
            if pd.isna(row[win_col]) or pd.isna(row[draw_col]):
                continue
            
            pH = float(row[win_col])
            pD = float(row[draw_col])
            pA = max(0.0, 1.0 - pH - pD)
            
            # Normalize probabilities
            total = pH + pD + pA
            pH /= total
            pD /= total
            pA /= total
            
            key = tuple(sorted([squad, opp]))
            
            matches.append({
                "home": squad,
                "away": opp,
                "pH": pH,
                "pD": pD,
                "pA": pA,
                "key": key
            })
    
    match_df = pd.DataFrame(matches).drop_duplicates(subset=["key"]).reset_index(drop=True)
    return match_df
