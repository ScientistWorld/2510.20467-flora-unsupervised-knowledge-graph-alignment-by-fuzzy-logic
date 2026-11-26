#!/usr/bin/env python3
"""Brute-force literal matcher for the OpenEA pair (no fuzzy rules, no relation alignment).

Every candidate pair (e1, e2) that shares at least one attribute value is scored by
an IDF-weighted count of shared values (rare values count more).  With --hops 1 a
single round of neighbour voting is added: every mutually-best literal pair votes
for all pairs of their graph neighbours (relation types ignored).  Output is the
gym's prediction TTL format; the evaluator applies bilateral max itself.
"""
from __future__ import annotations

import argparse
import math
import re
from collections import defaultdict
from pathlib import Path

DT_RE = re.compile(r'^"(.*)"\^\^<[^>]*>$')


def norm(v: str) -> str:
    v = v.strip()
    m = DT_RE.match(v)
    if m:
        v = m.group(1)
    v = v.strip('"').lower()
    v = " ".join(v.split())
    try:  # 6480.0 == 6480
        f = float(v)
        if math.isfinite(f):
            v = repr(f)
    except ValueError:
        pass
    return v


def read_attrs(path: Path):
    idx = defaultdict(set)
    for line in path.open(encoding="utf-8"):
        parts = line.rstrip("\n").split("\t", 2)
        if len(parts) < 3 or not parts[2].strip():
            continue
        idx[norm(parts[2])].add(parts[0])
    return idx


def read_neighbours(path: Path):
    nb = defaultdict(set)
    for line in path.open(encoding="utf-8"):
        parts = line.rstrip("\n").split("\t")
        if len(parts) < 3:
            continue
        nb[parts[0]].add(parts[2]); nb[parts[2]].add(parts[0])
    return nb


def bilateral(scores):
    best_l = {l: max(d.items(), key=lambda kv: kv[1])[0] for l, d in scores.items() if d}
    best_r = {}
    for l, d in scores.items():
        for r, s in d.items():
            if r not in best_r or s > best_r[r][1]:
                best_r[r] = (l, s)
    return {(l, r) for l, r in best_l.items() if best_r.get(r, (None,))[0] == l}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--hops", type=int, default=0)
    ap.add_argument("--max-pairs-per-value", type=int, default=400)
    a = ap.parse_args()
    d = Path(a.dataset)
    i1, i2 = read_attrs(d / "attr_triples_1"), read_attrs(d / "attr_triples_2")
    scores = defaultdict(lambda: defaultdict(float))
    for v, s1 in i1.items():
        s2 = i2.get(v)
        if not s2 or len(s1) * len(s2) > a.max_pairs_per_value:
            continue
        w = 1.0 / (len(s1) * len(s2))
        for x in s1:
            for y in s2:
                scores[x][y] += w
    print(f"literal candidate pairs: {sum(len(v) for v in scores.values())}")
    if a.hops >= 1:
        nb1, nb2 = read_neighbours(d / "rel_triples_1"), read_neighbours(d / "rel_triples_2")
        anchors = bilateral(scores)
        struct = defaultdict(lambda: defaultdict(float))
        for x, y in anchors:
            n1, n2 = nb1.get(x, ()), nb2.get(y, ())
            if not n1 or not n2 or len(n1) * len(n2) > 5000:
                continue
            w = 1.0 / (len(n1) * len(n2))
            for p in n1:
                for q in n2:
                    struct[p][q] += w
        for p, dq in struct.items():
            for q, s in dq.items():
                scores[p][q] += s
        print(f"anchors used for one-hop vote: {len(anchors)}")
    smax = max((s for dq in scores.values() for s in dq.values()), default=1.0)
    with open(a.out, "w", encoding="utf-8") as fh:
        for x, dq in scores.items():
            for y, s in dq.items():
                fh.write(f"{x}\towl:sameAs\t{y}\t.#\t{0.11 + 0.89 * s / smax}\n")


if __name__ == "__main__":
    main()
