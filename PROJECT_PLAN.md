# Seating Planner Project Plan

## Goal
Build a Python seating planner for large social events such as graduation banquets, weddings, or conferences.

The planner must:
- keep each graduate and their guests seated together at the same table
- support arbitrary table layouts and capacities
- incorporate graduate "nearby" preferences
- work for large events such as ~1600 guests
- accept input files such as CSV and produce a seating plan output

## Stage 1: Project scaffold and input parsing
1. Create a Python package under `seat_planner/`
2. Define domain models for graduates, guest groups, and tables
3. Build CSV input parsing for graduates and tables
4. Add tests for parsing and validation
5. Create a git commit for this stage after completion

## Stage 2: Basic seating assignment
1. Implement a simple solver that assigns groups to tables by capacity
2. Guarantee each group stays together
3. Return a valid assignment or indicate unassigned groups
4. Add tests for exact fit and overflow cases
5. Create a git commit for this stage after completion

## Stage 3: Friend preference scoring ✅
1. Add support for graduate "nearby" friend lists
2. Score friendly assignments on the same table first
3. Improve assignment heuristics to prefer friend proximity
4. Add tests for preference-aware seating
5. Create a git commit for this stage after completion

## Stage 4: Venue layout and nearby tables ✅
1. Model table layout with optional row/column or adjacency metadata
2. Implement a proximity score for adjacent tables
3. Use layout data when choosing assignments
4. Test layout-based seating behavior
5. Create a git commit for this stage after completion

## Stage 5: CLI and integration ✅
1. Add a command-line interface in `seat_planner/cli.py`
2. Load input CSVs and save output seating plans
3. Provide a simple `main.py` launcher
4. Add end-to-end integration tests
5. Create a git commit for this stage after completion

## Notes
- Keep the solver generic and extensible for future improvements
- Use incremental development with tests at each stage
- Prefer simple inputs first; add layout and adjacency later

## Future Enhancements
- Improve solver algorithm (e.g., local search for better friend clustering)
- Add more layout options (e.g., distance-based adjacency)
- Support for multiple events or batch processing
- GUI or web interface for easier use
