"""Decode side assignments after the independent readers have returned their choices."""

from collections import Counter
from pathlib import Path
import json

runs = {}
for name, prefix in [
    ("first", "first_"),
    ("second", "second_"),
    ("third", "third_"),
    ("final", ""),
]:
    key = json.loads(
        Path(
            "audit/" + (prefix + "key" if prefix else "am70_key") + ".json"
        ).read_text()
    )
    result = Counter()
    views = {}
    for reader in [1, 2]:
        votes = Path(f"audit/{prefix}reader{reader}.txt").read_text().splitlines()
        assert len(votes) == 14
        for line in votes:
            number, choice, confidence, *reason = line.split()
            side = key[f"r{reader}"]["plate_" + number + ".png"]
            if side["view"] == "repeat":
                result["control_ties"] += int(choice == "Tie")
            else:
                v = side[choice] if choice != "Tie" else "tie"
                result[v] += 1
                views.setdefault(side["view"], []).append(v)
    runs[name] = dict(totals=dict(result), by_view=views)
Path("audit/judging.json").write_text(json.dumps(runs, indent=1) + "\n")
print(runs["final"])
