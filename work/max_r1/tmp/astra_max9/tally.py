"""Decode the independently side-swapped votes and retain control ties."""

import csv, json
from collections import Counter
from pathlib import Path


def tally():
    key = json.loads(Path("audit/blind_key.json").read_text())
    out = {}
    for i in ["1", "2"]:
        with open("audit/reader" + i + ".tsv") as fp:
            rows = list(csv.DictReader(fp, delimiter="\t"))
        assert len(rows) == len(key[i]) == 18
        for row in rows:
            name, side = key[i][row["plate"] + ".png"]
            r = out.setdefault(name, {"realism": Counter(), "drawing": Counter()})
            for question in r:
                answer = row[question]
                assert answer in ["A", "B", "tie"]
                r[question][
                    "tie" if answer == "tie" else "new" if answer == side else "before"
                ] += 1
    Path("audit/judging.json").write_text(json.dumps(out, indent=1))
    print(
        {
            q: sum((v[q] for k, v in out.items() if k != "control"), Counter())
            for q in ["realism", "drawing"]
        },
        out["control"],
    )


if __name__ == "__main__":
    tally()
