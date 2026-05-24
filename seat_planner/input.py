from __future__ import annotations

import csv
from pathlib import Path
from typing import Dict, Iterable, List

from .models import GraduateGroup, Table


def _parse_int(value: str, field_name: str) -> int:
    try:
        return int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Invalid integer for {field_name}: {value}") from exc


def _validate_must_sit_together_bidirectional(groups_dict: Dict[str, GraduateGroup]) -> None:
    """Validate that must_sit_together_ids references are bidirectional.
    
    If graduate A lists B as must_sit_together, then B must also list A.
    """
    for graduate_id, group in groups_dict.items():
        for referenced_id in group.must_sit_together_ids:
            if referenced_id not in groups_dict:
                raise ValueError(
                    f"Graduate {graduate_id} references unknown graduate {referenced_id} "
                    f"in must_sit_together_ids"
                )
            referenced_group = groups_dict[referenced_id]
            if graduate_id not in referenced_group.must_sit_together_ids:
                raise ValueError(
                    f"Graduate {graduate_id} lists {referenced_id} in must_sit_together_ids, "
                    f"but {referenced_id} does not list {graduate_id}. "
                    f"must_sit_together_ids must be bidirectional."
                )


def parse_graduates_csv(path: str | Path) -> List[GraduateGroup]:
    path = Path(path)
    groups_dict: Dict[str, GraduateGroup] = {}

    with path.open(newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            graduate_id = (row.get("graduate_id") or "").strip()
            if not graduate_id:
                raise ValueError("graduate_id is required for every graduate row")

            group_size = _parse_int((row.get("group_size") or "").strip() or "0", "group_size")
            if group_size < 1:
                raise ValueError("group_size must be at least 1")

            nearby_raw = (row.get("nearby_ids") or "").strip()
            nearby_ids = [item.strip() for item in nearby_raw.split(";") if item.strip()]

            must_sit_together_raw = (row.get("must_sit_together_ids") or "").strip()
            must_sit_together_ids = [item.strip() for item in must_sit_together_raw.split(";") if item.strip()]

            groups_dict[graduate_id] = GraduateGroup(
                graduate_id=graduate_id,
                name=(row.get("name") or "").strip() or None,
                group_size=group_size,
                nearby_ids=nearby_ids,
                must_sit_together_ids=must_sit_together_ids,
            )

    # Validate bidirectional references for must_sit_together_ids
    _validate_must_sit_together_bidirectional(groups_dict)

    return list(groups_dict.values())


def parse_tables_csv(path: str | Path) -> List[Table]:
    path = Path(path)
    tables: List[Table] = []

    with path.open(newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            table_id = (row.get("table_id") or "").strip()
            if not table_id:
                raise ValueError("table_id is required for every table row")

            capacity = _parse_int((row.get("capacity") or "").strip() or "0", "capacity")
            if capacity < 1:
                raise ValueError("capacity must be at least 1")

            row_value = row.get("row")
            col_value = row.get("col")
            tables.append(
                Table(
                    table_id=table_id,
                    capacity=capacity,
                    row=_parse_int(row_value.strip(), "row") if row_value and row_value.strip() else None,
                    col=_parse_int(col_value.strip(), "col") if col_value and col_value.strip() else None,
                    section=(row.get("section") or "").strip() or None,
                )
            )

    return tables


def parse_assignment_csv(path: str | Path) -> Dict[str, List[GraduateGroup]]:
    path = Path(path)
    assignment: Dict[str, List[GraduateGroup]] = {}

    with path.open(newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            table_id = (row.get("table_id") or "").strip()
            if not table_id:
                raise ValueError("table_id is required for every assignment row")

            graduate_id = (row.get("graduate_id") or "").strip()
            if not graduate_id:
                raise ValueError("graduate_id is required for every assignment row")

            group_size = _parse_int((row.get("group_size") or "").strip() or "0", "group_size")
            if group_size < 1:
                raise ValueError("group_size must be at least 1")

            name = (row.get("name") or "").strip() or None

            group = GraduateGroup(
                graduate_id=graduate_id,
                name=name,
                group_size=group_size,
                nearby_ids=[],  # Not included in assignment CSV
            )

            if table_id not in assignment:
                assignment[table_id] = []
            assignment[table_id].append(group)

    return assignment
