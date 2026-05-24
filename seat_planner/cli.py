from __future__ import annotations

import argparse
import csv
from pathlib import Path

from .input import parse_graduates_csv, parse_tables_csv, parse_assignment_csv
from .models import VenueLayout, GraduateGroup
from .solver import AssignmentResult, assign_groups_to_tables, assign_groups_with_cp
from .visualize import ascii_assignment_grid, render_assignment_grid, html_assignment_grid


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
    subparsers = parser.add_subparsers(dest='command', required=True, help='Available commands')

    # Assign command
    assign_parser = subparsers.add_parser('assign', help='Assign graduates to tables')
    assign_parser.add_argument("--graduates", required=True, help="Path to graduates CSV")
    assign_parser.add_argument("--tables", required=True, help="Path to tables CSV")
    assign_parser.add_argument("--output", required=True, help="Path to output assignment CSV")
    assign_parser.add_argument("--algorithm", choices=["greedy", "cp"], default="greedy", help="Algorithm to use: greedy or constraint programming (cp)")
    assign_parser.add_argument("--verbose", action="store_true", help="Print progress information when using the CP solver")

    # Visualize command
    visualize_parser = subparsers.add_parser('visualize', help='Visualize an existing seating assignment')
    visualize_parser.add_argument("--assignment-csv", required=True, help="Path to assignment CSV")
    visualize_parser.add_argument("--tables-csv", required=True, help="Path to tables CSV")
    visualize_parser.add_argument("--output-file", help="Path to save PNG visualization (if not specified, displays interactively)")
    visualize_parser.add_argument("--ascii", action='store_true', help="Print ASCII grid to console instead of PNG")
    visualize_parser.add_argument("--html-output", help="Path to save HTML visualization")

    args = parser.parse_args(argv)

    if args.command == 'assign':
        groups = parse_graduates_csv(args.graduates)
        tables = parse_tables_csv(args.tables)
        venue = VenueLayout.from_tables(tables)

        if args.algorithm == "cp":
            result = assign_groups_with_cp(groups, venue, progress=args.verbose)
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
            
            if result.invalid_constraints:
                # Filter to only multi-member constraints (exclude single graduates)
                multi_member_constraints = [c for c in result.invalid_constraints if ";" in c]
                if multi_member_constraints:
                    print(f"\nConstraint violations ({len(multi_member_constraints)}):")
                    for constraint in multi_member_constraints:
                        print(f"  - {constraint}")
            
            return 1

        print(f"Wrote seating plan to {args.output}")
        return 0

    elif args.command == 'visualize':
        tables = parse_tables_csv(args.tables_csv)
        venue = VenueLayout.from_tables(tables)
        assignment = parse_assignment_csv(args.assignment_csv)
        result = AssignmentResult(table_assignments=assignment, unassigned_groups=[])

        if args.ascii:
            print(ascii_assignment_grid(result, venue))
        elif args.html_output:
            html_content = html_assignment_grid(result, venue)
            Path(args.html_output).write_text(html_content, encoding='utf-8')
            print(f"Saved HTML visualization to {args.html_output}")
        else:
            output = render_assignment_grid(result, venue, args.output_file)
            if output:
                print(f"Saved visualization to {output}")
        return 0
