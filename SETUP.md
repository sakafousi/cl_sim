# Setup Guide

## Quick Start

1. **Move your data files** (if not already done):
   ```powershell
   # Run the setup script
   .\setup_data.ps1
   
   # Or manually move the files:
   Move-Item ucl_current_points.xlsx data/
   Move-Item ucl_matches.xlsx data/
   ```

2. **Install the package**:

   **Using uv (recommended - fastest)**:
   ```bash
   # Install uv first if needed
   # Windows: powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
   # macOS/Linux: curl -LsSf https://astral.sh/uv/install.sh | sh
   
   uv pip install -e .
   # Or sync all dependencies
   uv sync
   ```
   
   **Using pip (alternative)**:
   ```bash
   pip install -e .
   ```
   
   Or install dependencies only:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the simulation**:
   ```bash
   python -m cl_simulator.main
   ```
   
   Or after installation:
   ```bash
   cl-sim
   ```

## Project Structure

The project now follows a proper `src` layout:

```
cl_simulator/
├── src/
│   └── cl_simulator/          # Main package
│       ├── __init__.py
│       ├── config.py          # Configuration
│       ├── data_loader.py     # Data loading
│       ├── simulation.py      # Monte Carlo engine
│       ├── analysis.py        # Analysis & visualization
│       └── main.py            # Entry point
├── data/                      # Input Excel files
│   ├── ucl_current_points.xlsx
│   └── ucl_matches.xlsx
├── output/                    # Generated outputs (auto-created)
│   ├── ucl_probabilities.xlsx
│   ├── ucl_position_heatmap.png
│   ├── ucl_qualification_odds.png
│   └── histograms/
├── tests/                     # Unit tests
├── docs/                      # Documentation
├── pyproject.toml            # Build configuration
├── requirements.txt          # Dependencies
└── README.md                 # Documentation
```

## Build System

The project uses modern Python packaging with `pyproject.toml`:

- **Build backend**: setuptools
- **Installation**: `pip install -e .` (editable mode)
- **Distribution**: `python -m build` (requires `build` package)

## Development

For development with testing tools:

```bash
pip install -r requirements-dev.txt
```

Run tests:
```bash
pytest
```

Format code:
```bash
black src/ tests/
```

## Migration from Old Script

The original `cl_sim.py` has been refactored into a modular structure:

- **Configuration** → `src/cl_simulator/config.py`
- **Data loading** → `src/cl_simulator/data_loader.py`
- **Simulation logic** → `src/cl_simulator/simulation.py`
- **Analysis & visualization** → `src/cl_simulator/analysis.py`
- **Main entry point** → `src/cl_simulator/main.py`

You can keep `cl_sim.py` as a backup, but the new structure is recommended for maintainability and extensibility.
