# Champions League Group Stage Simulator

A Monte Carlo simulation tool for analyzing Champions League group stage scenarios and predicting qualification probabilities.

## Features

- Monte Carlo simulation of remaining Champions League matches
- Probability calculations for final positions (Top-8, 9-24, 25-36)
- Visualization outputs:
  - Position probability heatmap
  - Qualification odds bar chart
  - Histograms of final points distribution for each team
- Excel output with detailed probability tables

## Project Structure

```
cl_simulator/
├── src/
│   └── cl_simulator/
│       ├── __init__.py
│       ├── config.py          # Configuration settings
│       ├── data_loader.py     # Data loading utilities
│       ├── simulation.py      # Monte Carlo simulation engine
│       ├── analysis.py        # Analysis and visualization
│       └── main.py            # Main entry point
├── data/
│   ├── ucl_current_points.xlsx  # Current standings
│   └── ucl_matches.xlsx         # Match fixtures and probabilities
├── output/                      # Generated outputs (created automatically)
│   ├── ucl_probabilities.xlsx
│   ├── ucl_position_heatmap.png
│   ├── ucl_qualification_odds.png
│   └── histograms/
├── tests/                       # Unit tests
├── docs/                        # Documentation
├── pyproject.toml              # Build configuration
├── requirements.txt            # Production dependencies
└── README.md                   # This file
```

## Installation

### Using uv (recommended - fastest)

1. Install `uv` if you haven't already:
   ```bash
   # On Windows (PowerShell)
   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
   
   # On macOS/Linux
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

2. Clone or download this repository
3. Install the package in development mode:

```bash
uv pip install -e .
```

Or sync dependencies:

```bash
uv sync
```

For development with testing and linting tools:

```bash
uv sync --extra dev
```

### Using pip (alternative)

1. Clone or download this repository
2. Install the package in development mode:

```bash
pip install -e .
```

Or install dependencies only:

```bash
pip install -r requirements.txt
```

### Development setup

For development with testing and linting tools:

```bash
pip install -r requirements-dev.txt
```

## Usage

### As a Python package

```python
from cl_simulator.main import main

main()
```

### As a command-line script

After installation, you can run:

```bash
cl-sim
```

### Direct execution

```bash
python -m cl_simulator.main
```

## Configuration

Edit `src/cl_simulator/config.py` to adjust:

- `N_SIMS`: Number of Monte Carlo simulations (default: 500,000)
- `RNG_SEED`: Random seed for reproducibility (default: 42)
- `GD_MARGIN_WEIGHTS`: Goal difference margin probabilities
- File paths and output directories

## Input Files

### ucl_current_points.xlsx

Excel file with columns:
- `Squad`: Team name
- `current points`: Current points in the competition
- `goal diff`: Current goal difference

### ucl_matches.xlsx

Excel file with match fixtures and probabilities. For each team (row), columns:
- `Squad`: Team name
- `game 6`, `game 7`, `game 8`: Opponent names
- `game 6 win %`, `game 7 win %`, `game 8 win %`: Win probabilities
- `game 6 draw%`, `game 7 draw%`, `game 8 draw%`: Draw probabilities

## Output Files

All outputs are saved to the `output/` directory:

- **ucl_probabilities.xlsx**: Excel file with two sheets:
  - Position probabilities: Probability of each team finishing in each position
  - Qualification odds: Probability of finishing in Top-8, 9-24, or 25-36
- **ucl_position_heatmap.png**: Heatmap visualization of position probabilities
- **ucl_qualification_odds.png**: Bar chart of qualification probabilities
- **histograms/**: Individual histograms for each team's final points distribution

## Development

### Running tests

```bash
pytest
```

### Code formatting

```bash
black src/ tests/
```

### Type checking

```bash
mypy src/
```

## Requirements

- Python 3.8+
- pandas >= 1.5.0
- numpy >= 1.23.0
- matplotlib >= 3.6.0
- openpyxl >= 3.0.0

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
