#!/usr/bin/env python3
"""Better-variant helper: turn an unsupervised scored candidate file (e.g. the
literal-overlap + one-hop baseline on the same KG pair) into pseudo seed links for
FLORA's optional training-data input.  Keeps the strictly mutual-best links (ties
dropped) whose confidence is at least --min-conf of the file's maximum.  No gold
alignment is read.  Output lines: ``kg1_entity <TAB> kg2_entity`` (FLORA then
fixes each seed at score 1.0)."""
from __future__ import annotations

import argparse
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidates", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--min-conf", type=float, default=0.0)
    a = ap.parse_args()
    rows = {}
    for line in Path(a.candidates).open(encoding="utf-8"):
        p = line.rstrip("\n").split("\t")
        if len(p) != 3:
            continue
        s = float(p[2])
        rows.setdefault(p[0], {})[p[1]] = max(s, rows.get(p[0], {}).get(p[1], -1.0))
    col = {}
    for l, row in rows.items():
        for r, s in row.items():
            b = col.get(r)
            col[r] = (s, 1, l) if b is None or s > b[0] else ((s, b[1] + 1, b[2]) if s == b[0] else b)
    out = []
    for l in sorted(rows):
        row = rows[l]
        top = max(row.values())
        best = [r for r, s in row.items() if s == top]
        if len(best) != 1 or top < a.min_conf:
            continue
        s, n, bl = col[best[0]]
        if s == top and n == 1 and bl == l:
            out.append((l, best[0]))
    path = Path(a.out)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        for l, r in out:
            fh.write(f"{l}\t{r}\n")
    print(f"wrote {len(out)} pseudo seed links to {path}")


if __name__ == "__main__":
    main()
