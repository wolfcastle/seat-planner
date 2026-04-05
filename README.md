# seat-planner
Utility for creating a seating plan for a large event like a graduation banquet given constraints

## Features
- Assigns graduates and their guests to tables while keeping groups together
- Prioritizes seating friends nearby (same table or adjacent tables)
- Supports venue layouts with table positions for adjacency calculation
- Command-line interface for CSV input/output

## Usage
1. Prepare CSV files:
   - `graduates.csv`: columns `graduate_id`, `name`, `group_size`, `nearby_ids` (semicolon-separated)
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

## Example
See `sample_data/` for example input files (graduates_100.csv, tables_100.csv).

## Development
- Install dependencies: `pip install -r requirements.txt`
- Run tests: `pytest`
- All stages completed with incremental commits.
