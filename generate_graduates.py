import csv
import numpy as np
from pathlib import Path
from typing import Dict, List


def _sample_group_size(min_seats: int, max_seats: int, rng: np.random.Generator) -> int:
    mean = (min_seats + max_seats) / 2
    std_dev = max((max_seats - min_seats) / 6, 0.5)
    size = int(np.round(np.clip(rng.normal(mean, std_dev), min_seats, max_seats)))
    return max(min_seats, min(max_seats, size))


def _build_friend_lists(num_graduates: int, max_friends: int, rng: np.random.Generator) -> Dict[str, List[str]]:
    graduate_ids = [f"G{i:03d}" for i in range(1, num_graduates + 1)]
    max_friends = min(max_friends, num_graduates - 1)
    desired_friend_count = [int(rng.integers(0, max_friends + 1)) for _ in range(num_graduates)]
    friends: Dict[str, set[str]] = {graduate_id: set() for graduate_id in graduate_ids}

    candidate_pairs = [(i, j) for i in range(num_graduates) for j in range(i + 1, num_graduates)]
    rng.shuffle(candidate_pairs)

    for i, j in candidate_pairs:
        id_i = graduate_ids[i]
        id_j = graduate_ids[j]
        if len(friends[id_i]) < desired_friend_count[i] and len(friends[id_j]) < desired_friend_count[j]:
            friends[id_i].add(id_j)
            friends[id_j].add(id_i)

    return {graduate_id: sorted(friend_ids) for graduate_id, friend_ids in friends.items()}


def generate_graduates_csv(
    num_graduates: int,
    min_seats: int,
    max_seats: int,
    max_friends: int = 0,
    output_path: str | Path = "graduates.csv",
    seed: int | None = None,
) -> None:
    """Generate a CSV file with graduate data for the given parameters."""
    rng = np.random.default_rng(seed)

    friend_lists: Dict[str, List[str]] = {}
    if max_friends > 0:
        friend_lists = _build_friend_lists(num_graduates, max_friends, rng)

    output_path = Path(output_path)
    with output_path.open("w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["graduate_id", "name", "group_size", "nearby_ids", "must_sit_together_ids"])

        for i in range(1, num_graduates + 1):
            size = _sample_group_size(min_seats, max_seats, rng)
            graduate_id = f"G{i:03d}"
            name = f"Graduate{i}"
            nearby_ids = ";".join(friend_lists.get(graduate_id, []))
            must_sit_together_ids = ""  # Empty by default; users can populate if needed
            writer.writerow([graduate_id, name, size, nearby_ids, must_sit_together_ids])


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Generate sample graduate CSV")
    parser.add_argument("--num-graduates", type=int, required=True, help="Number of graduates")
    parser.add_argument("--min-seats", type=int, required=True, help="Minimum seats per graduate")
    parser.add_argument("--max-seats", type=int, required=True, help="Maximum seats per graduate")
    parser.add_argument("--max-friends", type=int, default=0, help="Maximum number of friends each graduate can list")
    parser.add_argument("--output", default="graduates.csv", help="Output CSV path")
    parser.add_argument("--seed", type=int, help="Random seed for reproducibility")

    args = parser.parse_args()
    generate_graduates_csv(
        args.num_graduates,
        args.min_seats,
        args.max_seats,
        args.max_friends,
        args.output,
        args.seed,
    )
    print(f"Generated {args.output}")