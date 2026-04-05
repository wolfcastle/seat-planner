import tempfile
from pathlib import Path

from seat_planner.cli import main


def test_cli_runs_and_writes_output(monkeypatch):
    graduates_csv = """graduate_id,name,group_size,nearby_ids
G1,Alice,2,
G2,Bob,1,
"""
    tables_csv = """table_id,capacity,row,col,section
T1,3,1,1,A
"""
    with tempfile.TemporaryDirectory() as tempdir:
        grads_path = Path(tempdir) / "graduates.csv"
        tables_path = Path(tempdir) / "tables.csv"
        output_path = Path(tempdir) / "assignment.csv"
        grads_path.write_text(graduates_csv, encoding="utf-8")
        tables_path.write_text(tables_csv, encoding="utf-8")

        result = main(["assign", "--graduates", str(grads_path), "--tables", str(tables_path), "--output", str(output_path)])
        assert result == 0
        assert output_path.exists()
        content = output_path.read_text(encoding="utf-8")
        assert "table_id,graduate_id,name,group_size" in content
        assert "G1" in content
        assert "G2" in content


def test_cli_integration_with_sample_data():
    # Use the sample data for end-to-end test
    sample_dir = Path(__file__).parent.parent / "sample_data"
    grads_path = sample_dir / "graduates_100.csv"
    tables_path = sample_dir / "tables_100.csv"
    
    with tempfile.TemporaryDirectory() as tempdir:
        output_path = Path(tempdir) / "assignment.csv"
        result = main(["assign", "--graduates", str(grads_path), "--tables", str(tables_path), "--output", str(output_path)])
        assert result == 0
        assert output_path.exists()
        content = output_path.read_text(encoding="utf-8")
        lines = content.strip().split('\n')
        assert len(lines) >= 17  # header + 16 graduates
        # Check that all graduates are assigned
        assigned_ids = set()
        for line in lines[1:]:
            parts = line.split(',')
            assigned_ids.add(parts[1])
        expected_ids = {f"{group}{i}" for group in "JNBG" for i in "1234"}
        assert assigned_ids == expected_ids


def test_cli_writes_unassigned_groups_when_needed():
    graduates_csv = """graduate_id,name,group_size,nearby_ids
G1,Alice,4,
G2,Bob,4,
G3,Charlie,4,
"""
    tables_csv = """table_id,capacity,row,col,section
T1,5,1,1,A
"""
    with tempfile.TemporaryDirectory() as tempdir:
        grads_path = Path(tempdir) / "graduates.csv"
        tables_path = Path(tempdir) / "tables.csv"
        output_path = Path(tempdir) / "assignment.csv"
        grads_path.write_text(graduates_csv, encoding="utf-8")
        tables_path.write_text(tables_csv, encoding="utf-8")

        result = main(["assign", "--graduates", str(grads_path), "--tables", str(tables_path), "--output", str(output_path)])
        assert result == 1
        assert output_path.exists()
        unassigned_path = output_path.with_name("assignment_unassigned.csv")
        assert unassigned_path.exists()
        unassigned_content = unassigned_path.read_text(encoding="utf-8")
        assert "G2" in unassigned_content or "G3" in unassigned_content


def test_cli_visualize_ascii(monkeypatch, capsys):
    assignment_csv = """table_id,graduate_id,name,group_size
T1,G1,Alice,2
T1,G2,Bob,1
"""
    tables_csv = """table_id,capacity,row,col,section
T1,3,1,1,A
"""
    with tempfile.TemporaryDirectory() as tempdir:
        assign_path = Path(tempdir) / "assignment.csv"
        tables_path = Path(tempdir) / "tables.csv"
        assign_path.write_text(assignment_csv, encoding="utf-8")
        tables_path.write_text(tables_csv, encoding="utf-8")

        result = main(["visualize", "--assignment-csv", str(assign_path), "--tables-csv", str(tables_path), "--ascii"])
        assert result == 0
        captured = capsys.readouterr()
        assert "T1 (3)" in captured.out
        assert "G1:2" in captured.out
        assert "G2:1" in captured.out
