import tempfile
from pathlib import Path

from generate_graduates import generate_graduates_csv


def _read_csv_rows(path: Path):
    text = path.read_text(encoding="utf-8").strip()
    lines = [line for line in text.splitlines() if line.strip()]
    return [line.split(",") for line in lines]


def test_generate_graduates_csv_max_friends():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False, encoding="utf-8") as tmp:
        output_path = Path(tmp.name)

    try:
        generate_graduates_csv(10, 4, 8, max_friends=3, output_path=output_path, seed=1)
        rows = _read_csv_rows(output_path)
        assert rows[0] == ["graduate_id", "name", "group_size", "nearby_ids"]

        friend_lists = {}
        for graduate_id, name, group_size, nearby_ids in rows[1:]:
            friends = [friend for friend in nearby_ids.split(";") if friend]
            friend_lists[graduate_id] = friends
            assert len(friends) <= 3

        for graduate_id, friends in friend_lists.items():
            for friend_id in friends:
                assert graduate_id in friend_lists[friend_id]
    finally:
        output_path.unlink(missing_ok=True)


def test_generate_graduates_csv_no_friends():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False, encoding="utf-8") as tmp:
        output_path = Path(tmp.name)

    try:
        generate_graduates_csv(5, 4, 6, max_friends=0, output_path=output_path, seed=2)
        rows = _read_csv_rows(output_path)
        for _, _, _, nearby_ids in rows[1:]:
            assert nearby_ids == ""
    finally:
        output_path.unlink(missing_ok=True)
