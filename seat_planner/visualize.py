from __future__ import annotations

from pathlib import Path
from typing import Iterable, List, Optional

from matplotlib import pyplot as plt
from matplotlib.patches import Rectangle

from .models import Table, VenueLayout
from .solver import AssignmentResult


def _resolve_grid_dimensions(tables: Iterable[Table]) -> tuple[int, int, int, int]:
    rows = [table.row for table in tables if table.row is not None]
    cols = [table.col for table in tables if table.col is not None]

    if rows and cols:
        return min(rows), max(rows), min(cols), max(cols)

    count = sum(1 for _ in tables)
    side = int(count ** 0.5)
    cols = side if side * side >= count else side + 1
    return 1, side, 1, cols


def _grid_position(table: Table) -> tuple[int, int]:
    if table.row is None or table.col is None:
        raise ValueError("Table row and col must be defined for visualization.")
    return table.row, table.col


def _seating_totals(result: AssignmentResult) -> tuple[int, int]:
    assigned_groups = [group for groups in result.table_assignments.values() for group in groups]
    total_graduates = len(assigned_groups)
    total_guests = sum(max(0, group.group_size - 1) for group in assigned_groups)
    return total_graduates, total_guests


def render_assignment_grid(result: AssignmentResult, venue: VenueLayout, output_path: Optional[str | Path] = None, dpi: int = 100) -> Optional[Path]:
    """Render an assignment grid image and optionally save it to a file."""
    min_row, max_row, min_col, max_col = _resolve_grid_dimensions(venue.tables)
    num_rows = max_row - min_row + 1
    num_cols = max_col - min_col + 1
    figsize = (max(6, num_cols * 1.5), max(4, num_rows * 1.2))

    fig, ax = plt.subplots(figsize=figsize)
    ax.set_xlim(0, num_cols)
    ax.set_ylim(0, num_rows)
    ax.invert_yaxis()
    ax.axis("off")

    total_graduates, total_guests = _seating_totals(result)
    summary = f"Graduates seated: {total_graduates}\nGuests seated: {total_guests}"
    fig.text(0.02, 0.02, summary, ha="left", va="bottom", fontsize=10, family="monospace")

    table_map = {table.table_id: table for table in venue.tables}

    for table in venue.tables:
        row, col = _grid_position(table)
        x = col - min_col
        y = row - min_row

        rect = Rectangle((x, y), 1, 1, fill=True, edgecolor="black", facecolor="#f0f0f0")
        ax.add_patch(rect)

        groups = result.table_assignments.get(table.table_id, [])
        lines: List[str] = [f"{table.table_id} ({table.capacity})"]
        for group in groups:
            lines.append(f"{group.graduate_id}:{group.group_size}")

        ax.text(
            x + 0.5,
            y + 0.5,
            "\n".join(lines),
            ha="center",
            va="center",
            fontsize=8,
            family="monospace",
        )

    ax.set_title("Seating Plan")
    plt.tight_layout()

    if output_path:
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(output_file, dpi=dpi)
        plt.close(fig)
        return output_file

    plt.show()
    plt.close(fig)
    return None


def ascii_assignment_grid(result: AssignmentResult, venue: VenueLayout) -> str:
    min_row, max_row, min_col, max_col = _resolve_grid_dimensions(venue.tables)
    num_rows = max_row - min_row + 1
    num_cols = max_col - min_col + 1

    grid: list[list[str]] = [["" for _ in range(num_cols)] for _ in range(num_rows)]
    for table in venue.tables:
        row, col = _grid_position(table)
        r = row - min_row
        c = col - min_col
        groups = result.table_assignments.get(table.table_id, [])
        lines = [f"{table.table_id} ({table.capacity})"]
        for group in groups:
            lines.append(f"{group.graduate_id}:{group.group_size}")
        grid[r][c] = " | ".join(lines)

    total_graduates, total_guests = _seating_totals(result)
    summary = [
        f"Graduates seated: {total_graduates}",
        f"Guests seated: {total_guests}",
        "",
    ]

    row_strings = []
    for r in range(num_rows):
        row_strings.append("  ".join(cell or "[empty]" for cell in grid[r]))
    return "\n".join(summary + row_strings)


def html_assignment_grid(result: AssignmentResult, venue: VenueLayout) -> str:
    min_row, max_row, min_col, max_col = _resolve_grid_dimensions(venue.tables)
    num_rows = max_row - min_row + 1
    num_cols = max_col - min_col + 1

    total_graduates, total_guests = _seating_totals(result)

    grid: list[list[str]] = [["" for _ in range(num_cols)] for _ in range(num_rows)]
    for table in venue.tables:
        row, col = _grid_position(table)
        r = row - min_row
        c = col - min_col
        groups = result.table_assignments.get(table.table_id, [])
        total_assigned = sum(group.group_size for group in groups)
        fullness = total_assigned / table.capacity if table.capacity > 0 else 0
        # Hue from 120 (green) to 0 (red) as fullness increases
        hue = 120 * (1 - fullness)
        color = f"hsl({hue:.0f}, 70%, 80%)"
        content = f"<strong>{table.table_id} ({table.capacity})</strong>"
        tooltip = "\n".join(f"{group.graduate_id}:{group.group_size}" for group in groups) if groups else "No assignments"
        grid[r][c] = f'<div class="cell" style="background-color: {color};" title="{tooltip}">{content}</div>'

    html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Seating Plan</title>
    <style>
        .grid {{
            display: grid;
            grid-template-columns: repeat({num_cols}, 1fr);
            gap: 10px;
            max-width: 1200px;
            margin: 0 auto;
        }}
        .summary {{
            max-width: 1200px;
            margin: 0 auto 16px auto;
            font-family: monospace;
            font-size: 14px;
            line-height: 1.4;
        }}
        .cell {{
            border: 1px solid black;
            padding: 10px;
            font-family: monospace;
            font-size: 12px;
            text-align: center;
        }}
        h1 {{
            text-align: center;
        }}
    </style>
</head>
<body>
    <h1>Seating Plan</h1>
    <div class="summary">
        <p>Graduates seated: {total_graduates}</p>
        <p>Guests seated: {total_guests}</p>
    </div>
    <div class="grid">
"""

    for r in range(num_rows):
        for c in range(num_cols):
            if grid[r][c]:
                html += grid[r][c]
            else:
                html += '<div class="cell">[empty]</div>'

    html += """
    </div>
</body>
</html>
"""
    return html
