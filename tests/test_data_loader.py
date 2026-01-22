"""Tests for data_loader module."""

import pytest
from pathlib import Path
from cl_simulator.data_loader import load_current_points, load_fixtures


def test_load_current_points():
    """Test loading current points data."""
    # This test requires the data files to be present
    # Skip if files don't exist
    data_dir = Path(__file__).parent.parent / "data"
    current_file = data_dir / "ucl_current_points.xlsx"
    
    if not current_file.exists():
        pytest.skip("Data file not found")
    
    teams, current_points, current_gd = load_current_points(current_file)
    
    assert len(teams) > 0
    assert len(current_points) == len(teams)
    assert len(current_gd) == len(teams)
    assert all(isinstance(pts, (int, float)) for pts in current_points.values())
    assert all(isinstance(gd, (int, float)) for gd in current_gd.values())


def test_load_fixtures():
    """Test loading fixtures data."""
    data_dir = Path(__file__).parent.parent / "data"
    fixtures_file = data_dir / "ucl_matches.xlsx"
    
    if not fixtures_file.exists():
        pytest.skip("Data file not found")
    
    match_df = load_fixtures(fixtures_file)
    
    assert len(match_df) > 0
    assert "home" in match_df.columns
    assert "away" in match_df.columns
    assert "pH" in match_df.columns
    assert "pD" in match_df.columns
    assert "pA" in match_df.columns
