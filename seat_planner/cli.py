from __future__ import annotations

import argparse
import csv
from pathlib import Path

from .input import parse_graduates_csv, parse_tables_csv
from .models import VenueLayout
from .solver import AssignmentResult, assign_groups_to_tables, assign_groups_with_cp


def write_assignment_csv(result: AssignmentResult, output_path: str | Path) -> None:
    output_path = Path(output_path)
    with output_path.open("w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["table_id", "graduate_id", "name", "group_size"])
        for table_id, groups in result.table_assignments.items():
            for group in groups:
                writer.writerow([table_id, group.graduate_id, group.name or "", group.group_size])


def write_unassigned_csv(unassigned_groups: list["GraduateGroup"], output_path: str | Path) -> None:
    output_path = Path(output_path)
    with output_path.open("w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["graduate_id", "name", "group_size", "nearby_ids"])
        for group in unassigned_groups:
            writer.writerow([group.graduate_id, group.name or "", group.group_size, ";".join(group.nearby_ids)])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Create a seating plan for a banquet.")
    parser.add_argument("--graduates", required=True, help="Path to graduates CSV")
    parser.add_argument("--tables", required=True, help="Path to tables CSV")
    parser.add_argument("--output", required=True, help="Path to output assignment CSV")
    parser.add_argument("--algorithm", choices=["greedy", "cp"], default="greedy", help="Algorithm to use: greedy or constraint programming (cp)")
    args = parser.parse_args(argv)

    groups = parse_graduates_csv(args.graduates)
    tables = parse_tables_csv(args.tables)
    venue = VenueLayout.from_tables(tables)

    if args.algorithm == "cp":
        result = assign_groups_with_cp(groups, venue)
    else:
        result = assign_groups_to_tables(groups, venue)

    write_assignment_csv(result, args.output)

    if result.unassigned_groups:
        output_path = Path(args.output)
        unassigned_output = output_path.with_name(f"{output_path.stem}_unassigned{output_path.suffix}")
        write_unassigned_csv(result.unassigned_groups, unassigned_output)
        print(f"Wrote seating plan to {args.output}")
        print(f"Wrote unassigned groups to {unassigned_output}")
        print(f"Warning: {len(result.unassigned_groups)} groups could not be assigned.")
        return 1

    print(f"Wrote seating plan to {args.output}")
    return 0
