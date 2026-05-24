from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import Dict, Iterable, List, Tuple

from ortools.sat.python import cp_model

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


def assign_groups_with_cp(groups: Iterable[GraduateGroup], venue: VenueLayout, progress: bool = False) -> AssignmentResult:
    model = cp_model.CpModel()
    groups_list = list(groups)
    tables_list = venue.tables
    num_groups = len(groups_list)
    num_tables = len(tables_list)

    # Variables: x[g][t] = 1 if group g assigned to table t
    x = {}
    for g in range(num_groups):
        for t in range(num_tables):
            x[g, t] = model.NewBoolVar(f'x_{g}_{t}')

    # Each group assigned to exactly one table
    for g in range(num_groups):
        model.Add(sum(x[g, t] for t in range(num_tables)) == 1)

    # Capacity constraints
    for t in range(num_tables):
        model.Add(sum(x[g, t] * groups_list[g].group_size for g in range(num_groups)) <= tables_list[t].capacity)

    # Objective: maximize friend proximity
    objective_terms = []
    z_same = {}
    z_adj = {}
    for g1 in range(num_groups):
        for g2 in range(g1 + 1, num_groups):
            if groups_list[g2].graduate_id in groups_list[g1].nearby_ids:
                # Same table: +2
                for t in range(num_tables):
                    z_same[g1, g2, t] = model.NewBoolVar(f'z_same_{g1}_{g2}_{t}')
                    model.AddMultiplicationEquality(z_same[g1, g2, t], [x[g1, t], x[g2, t]])
                    objective_terms.append(2 * z_same[g1, g2, t])
                # Adjacent tables: +1
                for t1 in range(num_tables):
                    for t2 in range(t1 + 1, num_tables):
                        if tables_list[t2].table_id in venue.neighbors(tables_list[t1].table_id):
                            z_adj[g1, g2, t1, t2] = model.NewBoolVar(f'z_adj_{g1}_{g2}_{t1}_{t2}')
                            model.AddMultiplicationEquality(z_adj[g1, g2, t1, t2], [x[g1, t1], x[g2, t2]])
                            objective_terms.append(z_adj[g1, g2, t1, t2])
                            z_adj[g1, g2, t2, t1] = model.NewBoolVar(f'z_adj_{g1}_{g2}_{t2}_{t1}')
                            model.AddMultiplicationEquality(z_adj[g1, g2, t2, t1], [x[g1, t2], x[g2, t1]])
                            objective_terms.append(z_adj[g1, g2, t2, t1])

    model.Maximize(sum(objective_terms))

    # Solve
    solver = cp_model.CpSolver()
    if progress:
        print(f"[CP solver] Solving {num_groups} groups on {num_tables} tables...", flush=True)
        if hasattr(solver.parameters, "log_search_progress"):
            solver.parameters.log_search_progress = True
        status = solver.Solve(model)
    else:
        status = solver.Solve(model)

    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        table_assignments = defaultdict(list)
        for g in range(num_groups):
            for t in range(num_tables):
                if solver.Value(x[g, t]):
                    table_assignments[tables_list[t].table_id].append(groups_list[g])
                    break
        return AssignmentResult(table_assignments=dict(table_assignments), unassigned_groups=[])
    else:
        # If no solution, fall back to greedy
        return assign_groups_to_tables(groups, venue)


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
