import csv
import numpy as np
from pathlib import Path


def generate_graduates_csv(num_graduates: int, min_seats: int, max_seats: int, output_path: str | Path = "graduates.csv", seed: int | None = None) -> None:
    """Generate a CSV file with graduate data for the given parameters."""
    if seed is not None:
        np.random.seed(seed)

    # Use normal distribution with mean at center, std dev to cover min-max
    mean = (min_seats + max_seats) / 2
    std_dev = (max_seats - min_seats) / 6  # 99.7% within 3 std dev, so 6 for full range

    output_path = Path(output_path)
    with output_path.open("w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["graduate_id", "name", "group_size", "nearby_ids"])

        for i in range(1, num_graduates + 1):
            # Generate group_size from normal, clip to min-max
            size = int(np.clip(np.random.normal(mean, std_dev), min_seats, max_seats))
            graduate_id = f"G{i:03d}"
            name = f"Graduate{i}"
            nearby_ids = ""  # Empty for now
            writer.writerow([graduate_id, name, size, nearby_ids])


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Generate sample graduate CSV")
    parser.add_argument("--num-graduates", type=int, required=True, help="Number of graduates")
    parser.add_argument("--min-seats", type=int, required=True, help="Minimum seats per graduate")
    parser.add_argument("--max-seats", type=int, required=True, help="Maximum seats per graduate")
    parser.add_argument("--output", default="graduates.csv", help="Output CSV path")
    parser.add_argument("--seed", type=int, help="Random seed for reproducibility")

    args = parser.parse_args()
    generate_graduates_csv(args.num_graduates, args.min_seats, args.max_seats, args.output, args.seed)
    print(f"Generated {args.output}")