#!/usr/bin/env python3
"""Better-variant post-processing: keep a one-to-one alignment as is and add, for
entities it leaves unmatched on both sides, the mutually-best links of a second
scored candidate file (e.g. the literal-overlap + one-hop baseline).  Added links
get a confidence below every original link."""
from __future__ import annotations

import argparse
from pathlib import Path


def read(path: Path):
    for line in path.open(encoding="utf-8"):
        parts = line.rstrip("\n").split("\t")
        if len(parts) >= 5 and parts[1] == "owl:sameAs":
            yield parts[0], parts[2], float(parts[4])
        elif len(parts) == 3:
            yield parts[0], parts[1], float(parts[2])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--extra", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    base = list(read(Path(a.base)))
    used_l = {l for l, _, _ in base}
    used_r = {r for _, r, _ in base}
    scores = {}
    for l, r, s in read(Path(a.extra)):
        if l in used_l or r in used_r:
            continue
        row = scores.setdefault(l, {})
        row[r] = max(s, row.get(r, -1.0))
    col = {}
    for l, row in scores.items():
        for r, s in row.items():
            b = col.get(r)
            col[r] = (s, 1, l) if b is None or s > b[0] else ((s, b[1] + 1, b[2]) if s == b[0] else b)
    added = []
    for l, row in scores.items():
        top = max(row.values())
        rs = [r for r, s in row.items() if s == top]
        if len(rs) == 1 and col[rs[0]][0] == top and col[rs[0]][1] == 1 and col[rs[0]][2] == l:
            added.append((l, rs[0]))
    floor = min((s for _, _, s in base), default=1.0)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as fh:
        for l, r, s in base:
            fh.write(f"{l}\t{r}\t{s}\n")
        for l, r in sorted(added):
            fh.write(f"{l}\t{r}\t{floor / 2}\n")
    print(f"kept {len(base)} links, added {len(added)}")


if __name__ == "__main__":
    main()
