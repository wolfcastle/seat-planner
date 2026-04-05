import csv
import tempfile
from pathlib import Path

from seat_planner.input import parse_graduates_csv, parse_tables_csv
from seat_planner.models import GraduateGroup, Table


def test_parse_graduates_csv():
    content = """graduate_id,name,group_size,nearby_ids
G1,Alice,3,G2;G3
G2,Bob,2,
"""
    with tempfile.NamedTemporaryFile(mode="w+", delete=False, suffix=".csv", encoding="utf-8") as tmp:
        tmp.write(content)
        tmp_path = Path(tmp.name)

    groups = parse_graduates_csv(tmp_path)
    assert len(groups) == 2
    assert groups[0] == GraduateGroup(graduate_id="G1", name="Alice", group_size=3, nearby_ids=["G2", "G3"])
    assert groups[1].group_size == 2


def test_parse_tables_csv():
    content = """table_id,capacity,row,col,section
T1,8,1,1,A
T2,10,1,2,B
"""
    with tempfile.NamedTemporaryFile(mode="w+", delete=False, suffix=".csv", encoding="utf-8") as tmp:
        tmp.write(content)
        tmp_path = Path(tmp.name)

    tables = parse_tables_csv(tmp_path)
    assert len(tables) == 2
    assert tables[0] == Table(table_id="T1", capacity=8, row=1, col=1, section="A")
    assert tables[1].capacity == 10
