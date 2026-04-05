from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import Dict, Iterable, List, Tuple

from .models import GraduateGroup, Table, VenueLayout

@dataclass(frozen=True)
class AssignmentResult:
    table_assignments: Dict[str, List[GraduateGroup]]
    unassigned_groups: List[GraduateGroup]


def assign_groups_to_tables(groups: Iterable[GraduateGroup], venue: VenueLayout) -> AssignmentResult:
    sorted_groups = sorted(groups, key=lambda group: group.group_size, reverse=True)
    tables = venue.tables
    sorted_tables = sorted(tables, key=lambda table: table.capacity)

    remaining_capacity = {table.table_id: table.capacity for table in sorted_tables}
    table_assignments: Dict[str, List[GraduateGroup]] = defaultdict(list)
    unassigned: List[GraduateGroup] = []

    # Track where each graduate is assigned
    graduate_to_table: Dict[str, str] = {}

    for group in sorted_groups:
        best_table_id = None
        best_score = -1
        best_capacity_after = None

        for table in sorted_tables:
            cap = remaining_capacity[table.table_id]
            if cap >= group.group_size:
                # Calculate friend score: 2 for same table, 1 for adjacent
                friend_score = 0
                for nearby_id in group.nearby_ids:
                    if nearby_id in graduate_to_table:
                        friend_table = graduate_to_table[nearby_id]
                        if friend_table == table.table_id:
                            friend_score += 2
                        elif friend_table in venue.neighbors(table.table_id):
                            friend_score += 1
                after = cap - group.group_size

                # Prefer higher friend score, then larger remaining capacity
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
        graduate_to_table[group.graduate_id] = best_table_id

    return AssignmentResult(table_assignments=dict(table_assignments), unassigned_groups=unassigned)


def validate_assignment(result: AssignmentResult, venue: VenueLayout) -> bool:
    capacity_by_table = {table.table_id: table.capacity for table in venue.tables}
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
