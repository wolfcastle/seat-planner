import tempfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

from seat_planner.models import GraduateGroup, Table, VenueLayout
from seat_planner.solver import AssignmentResult
from seat_planner.visualize import ascii_assignment_grid, render_assignment_grid, html_assignment_grid


def test_ascii_assignment_grid():
    tables = [
        Table(table_id="T1", capacity=8, row=1, col=1),
        Table(table_id="T2", capacity=8, row=1, col=2),
    ]
    venue = VenueLayout.from_tables(tables)
    result = AssignmentResult(
        table_assignments={"T1": [GraduateGroup(graduate_id="G1", name="Alice", group_size=3)], "T2": []},
        unassigned_groups=[],
    )

    output = ascii_assignment_grid(result, venue)
    assert "Graduates seated: 1" in output
    assert "Guests seated: 2" in output
    assert "T1 (8)" in output
    assert "G1:3" in output
    assert "T2 (8)" in output


def test_render_assignment_grid_writes_file():
    tables = [
        Table(table_id="T1", capacity=8, row=1, col=1),
        Table(table_id="T2", capacity=8, row=1, col=2),
    ]
    venue = VenueLayout.from_tables(tables)
    result = AssignmentResult(
        table_assignments={"T1": [GraduateGroup(graduate_id="G1", name="Alice", group_size=3)]},
        unassigned_groups=[],
    )

    with tempfile.TemporaryDirectory() as tempdir:
        output_path = Path(tempdir) / "assignment.png"
        returned = render_assignment_grid(result, venue, output_path)
        assert returned == output_path
        assert output_path.exists()


def test_html_assignment_grid():
    tables = [
        Table(table_id="T1", capacity=8, row=1, col=1),
        Table(table_id="T2", capacity=8, row=1, col=2),
    ]
    venue = VenueLayout.from_tables(tables)
    result = AssignmentResult(
        table_assignments={"T1": [GraduateGroup(graduate_id="G1", name="Alice", group_size=3)], "T2": []},
        unassigned_groups=[],
    )

    output = html_assignment_grid(result, venue)
    assert "<!DOCTYPE html>" in output
    assert "<title>Seating Plan</title>" in output
    assert "Graduates seated: 1" in output
    assert "Guests seated: 2" in output
    assert "T1 (8)" in output
    assert "T2 (8)" in output
    assert '<div class="cell"' in output
    assert 'style="background-color:' in output
    assert 'title="G1:3"' in output
    assert 'title="No assignments"' in output
