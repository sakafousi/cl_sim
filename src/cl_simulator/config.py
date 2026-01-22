"""Configuration settings for the simulation."""

from pathlib import Path

# Project root directory
PROJECT_ROOT = Path(__file__).parent.parent.parent

# Data directories
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "output"

# Input files
FIXTURES_FILE = DATA_DIR / "ucl_matches.xlsx"
CURRENT_FILE = DATA_DIR / "ucl_current_points.xlsx"

# Output files
OUTPUT_EXCEL = OUTPUT_DIR / "ucl_probabilities.xlsx"
HEATMAP_PNG = OUTPUT_DIR / "ucl_position_heatmap.png"
QUAL_PNG = OUTPUT_DIR / "ucl_qualification_odds.png"
HIST_DIR = OUTPUT_DIR / "histograms"

# Simulation parameters
N_SIMS = 500000  # Number of Monte Carlo simulations
RNG_SEED = 42  # Random number generator seed

# Goal difference margin probabilities
GD_MARGIN_WEIGHTS = [0.48, 0.30, 0.22]  # For margins 1, 2, 3
GD_MARGINS = [1, 2, 3]

# Position thresholds
TOP_8_THRESHOLD = 8
TOP_24_THRESHOLD = 24
TOP_36_THRESHOLD = 36

# Create output directories
OUTPUT_DIR.mkdir(exist_ok=True)
HIST_DIR.mkdir(exist_ok=True)
