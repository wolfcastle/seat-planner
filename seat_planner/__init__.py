"""Seat planner package."""

from .cli import main
from .input import parse_graduates_csv, parse_tables_csv
from .solver import assign_groups_to_tables, assign_groups_with_cp
from .visualize import ascii_assignment_grid, render_assignment_grid

__all__ = [
    "main",
    "parse_graduates_csv",
    "parse_tables_csv",
    "assign_groups_to_tables",
    "assign_groups_with_cp",
    "ascii_assignment_grid",
    "render_assignment_grid",
]
