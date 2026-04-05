from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import Dict, Iterable, List, Tuple

from .models import GraduateGroup, Table

@dataclass(frozen=True)
class AssignmentResult:
    table_assignments: Dict[str, List[GraduateGroup]]
    unassigned_groups: List[GraduateGroup]


def assign_groups_to_tables(groups: Iterable[GraduateGroup], tables: Iterable[Table]) -> AssignmentResult:
    sorted_groups = sorted(groups, key=lambda group: group.group_size, reverse=True)
    sorted_tables = sorted(tables, key=lambda table: table.capacity)

    remaining_capacity = {table.table_id: table.capacity for table in sorted_tables}
    table_assignments: Dict[str, List[GraduateGroup]] = defaultdict(list)
    unassigned: List[GraduateGroup] = []

    # Build a set of assigned graduate IDs for quick lookup
    assigned_graduates = set()

    for group in sorted_groups:
        best_table_id = None
        best_score = -1
        best_capacity_after = None

        for table in sorted_tables:
            cap = remaining_capacity[table.table_id]
            if cap >= group.group_size:
                # Calculate friend score: number of nearby friends already at this table
                friend_score = sum(
                    1 for nearby_id in group.nearby_ids
                    if nearby_id in assigned_graduates and any(g.graduate_id == nearby_id for g in table_assignments[table.table_id])
                )
                after = cap - group.group_size

                # Prefer higher friend score, then larger remaining capacity (less tight fit)
                if (friend_score > best_score or
                    (friend_score == best_score and (best_capacity_after is None or after > best_capacity_after))):
                    best_table_id = table.table_id
                    best_score = friend_score
                    best_capacity_after = after

        if best_table_id is None:
            unassigned.append(group)
            continue

        table_assignments[best_table_id].append(group)
        remaining_capacity[best_table_id] -= group.group_size
        assigned_graduates.add(group.graduate_id)

    return AssignmentResult(table_assignments=dict(table_assignments), unassigned_groups=unassigned)


def validate_assignment(result: AssignmentResult, tables: Iterable[Table]) -> bool:
    capacity_by_table = {table.table_id: table.capacity for table in tables}
    for table_id, groups in result.table_assignments.items():
        total = sum(group.group_size for group in groups)
        if total > capacity_by_table.get(table_id, 0):
            return False
    return True


def calculate_friend_score(result: AssignmentResult) -> int:
    """Calculate total friend proximity score: number of friend pairs at the same table."""
    score = 0
    for groups in result.table_assignments.values():
        graduate_ids = {group.graduate_id for group in groups}
        for group in groups:
            for nearby_id in group.nearby_ids:
                if nearby_id in graduate_ids:
                    score += 1
    # Since each pair is counted twice (A wants B, B wants A), divide by 2
    return score // 2
