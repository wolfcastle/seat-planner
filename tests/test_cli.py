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

        result = main(["--graduates", str(grads_path), "--tables", str(tables_path), "--output", str(output_path)])
        assert result == 0
        assert output_path.exists()
        assert output_path.read_text(encoding="utf-8").startswith("table_id,graduate_id,name,group_size")
