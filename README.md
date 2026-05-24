# seat-planner
Utility for creating a seating plan for a large event like a graduation banquet given constraints

## Features
- Assigns graduates and their guests to tables while keeping groups together
- Prioritizes seating friends nearby (same table or adjacent tables)
- Supports venue layouts with table positions for adjacency calculation
- Command-line interface for CSV input/output

## Usage
1. Prepare CSV files:
   - `graduates.csv`: columns `graduate_id`, `name`, `group_size`, `nearby_ids`, `must_sit_together_ids` (both semicolon-separated)
   - `tables.csv`: columns `table_id`, `capacity`, `row`, `col`, `section` (row/col optional for adjacency)

2. Run the planner:
   ```
   python main.py assign --graduates graduates.csv --tables tables.csv --output assignment.csv [--algorithm greedy|cp]
   ```
   - `greedy`: Fast heuristic (default)
   - `cp`: Constraint programming for optimal friend clustering (slower but better quality)

3. Check the output CSV for table assignments.

4. Visualize the assignment:
   ```
   python main.py visualize --assignment-csv assignment.csv --tables-csv tables.csv [--output-file plan.png] [--ascii]
   ```
   - `--ascii`: Print text-based grid to console
   - `--output-file`: Save PNG image (otherwise displays interactively)

## Data Generation Utilities
Generate sample CSV files for testing:

- Tables: `python generate_tables.py --num-tables 12 --capacity 10 --output tables.csv`
  - Optional: `--grid-rows 3 --grid-cols 4` for custom grid layout

- Graduates: `python generate_graduates.py --num-graduates 100 --min-seats 4 --max-seats 9 --max-friends 3 --output graduates.csv`
  - Uses normal distribution for group sizes
  - Generates friend lists for each graduate with a maximum number of friends
  - Optional: `--seed 42` for reproducible results

## Visualization
The package includes a table grid visualizer accessible via command line:

- `ascii_assignment_grid(result, venue)` returns a text-based table layout
- `render_assignment_grid(result, venue, output_path)` saves a PNG image

Use the `visualize` command as shown above, or from Python after building a seating assignment.

## Constraints

### Soft Constraints: `nearby_ids`
Each graduate can optionally list friends they'd like to sit near. The algorithm will try to honor these requests:
- Same table: +2 priority
- Adjacent table: +1 priority
- If a friend cannot be seated nearby, the graduate is still assigned (no hard requirement)

Example in graduates.csv:
```
graduate_id,name,group_size,nearby_ids,must_sit_together_ids
G001,Alice,2,G002;G003,
G002,Bob,2,G001,
G003,Carol,1,G001,
```

### Hard Constraints: `must_sit_together_ids`
Some graduates must sit at the same table (e.g., siblings with separate tickets). These are hard constraints:
- If all members of a must-sit-together group fit at a single table, they are seated together
- If any member of the group cannot fit at a single table, **the entire group remains unassigned** (atomic failure)
- Constraints must be bidirectional: if graduate A lists B, then B must list A

Example in graduates.csv:
```
graduate_id,name,group_size,nearby_ids,must_sit_together_ids
G101,Sibling A,2,,G102
G102,Sibling B,3,,G101
G103,Friend,2,,
```

In this example, G101 and G102 must sit together (total: 5 seats). If no table has at least 5 consecutive seats, both G101 and G102 will be marked unassigned.

**Warning messages** will indicate which constraint groups could not be satisfied during assignment.

## Example
See `sample_data/` for example input files (graduates_100.csv, tables_100.csv).

## Development
- Install dependencies: `pip install -r requirements.txt`
- Run tests: `pytest`
- All stages completed with incremental commits.
