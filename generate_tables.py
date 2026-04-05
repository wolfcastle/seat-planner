import csv
import math
from pathlib import Path


def find_grid_size(num_tables: int) -> tuple[int, int]:
    """Find grid dimensions closest to square for the given number of tables."""
    # Find the smallest r*c >= num_tables with r <= c and minimizing c - r
    best_r, best_c = 1, num_tables
    min_diff = num_tables - 1

    for r in range(1, int(math.sqrt(num_tables)) + 1):
        c = math.ceil(num_tables / r)
        if c >= r and c - r < min_diff:
            min_diff = c - r
            best_r, best_c = r, c

    return best_r, best_c


def generate_tables_csv(num_tables: int, capacity: int, grid_rows: int | None = None, grid_cols: int | None = None, output_path: str | Path = "tables.csv") -> None:
    """Generate a CSV file with table data for the given parameters."""
    if grid_rows is None or grid_cols is None:
        grid_rows, grid_cols = find_grid_size(num_tables)

    if grid_rows * grid_cols < num_tables:
        raise ValueError(f"Grid {grid_rows}x{grid_cols} is too small for {num_tables} tables")

    output_path = Path(output_path)
    with output_path.open("w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["table_id", "capacity", "row", "col", "section"])

        table_count = 0
        for r in range(1, grid_rows + 1):
            for c in range(1, grid_cols + 1):
                if table_count >= num_tables:
                    break
                table_id = f"T{table_count + 1:02d}"
                writer.writerow([table_id, capacity, r, c, "Main"])
                table_count += 1


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Generate sample table CSV")
    parser.add_argument("--num-tables", type=int, required=True, help="Number of tables")
    parser.add_argument("--capacity", type=int, required=True, help="Capacity per table")
    parser.add_argument("--grid-rows", type=int, help="Number of rows in grid")
    parser.add_argument("--grid-cols", type=int, help="Number of columns in grid")
    parser.add_argument("--output", default="tables.csv", help="Output CSV path")

    args = parser.parse_args()
    generate_tables_csv(args.num_tables, args.capacity, args.grid_rows, args.grid_cols, args.output)
    print(f"Generated {args.output}")