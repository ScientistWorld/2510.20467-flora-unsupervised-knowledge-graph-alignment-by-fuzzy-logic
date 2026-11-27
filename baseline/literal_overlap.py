#!/usr/bin/env python3
"""Literal-overlap baseline for unsupervised KG entity alignment (no fuzzy rules).

Brute force over every candidate pair: (e1, e2) is scored by an IDF-weighted
count of the attribute values (literals) the two entities share after light
normalisation (case, whitespace, datatype suffix, 6480.0 == 6480).  Values shared
by too many entity pairs are skipped as uninformative.  With --hops 1, every
mutually-best literal pair additionally casts one vote for every pair of their
graph neighbours (relation types ignored) - a single, untyped propagation step.

Output: TSV ``kg1_entity <TAB> kg2_entity <TAB> confidence`` with confidences in
[0, 1]; the evaluator applies its own one-to-one decoding.
"""
from __future__ import annotations

import argparse
import math
import re
from collections import defaultdict
from pathlib import Path

DT_RE = re.compile(r'^"(.*)"\^\^<[^>]*>$')


def norm(value: str) -> str:
    value = value.strip()
    m = DT_RE.match(value)
    if m:
        value = m.group(1)
    value = " ".join(value.strip('"').lower().split())
    try:
        f = float(value)
        if math.isfinite(f):
            value = repr(f)
    except ValueError:
        pass
    return value


def read_attrs(path: Path):
    index = defaultdict(set)
    for line in path.open(encoding="utf-8"):
        parts = line.rstrip("\n").split("\t", 2)
        if len(parts) < 3 or not parts[2].strip():
            continue
        index[norm(parts[2])].add(parts[0])
    return index


def read_neighbours(path: Path):
    nb = defaultdict(set)
    for line in path.open(encoding="utf-8"):
        parts = line.rstrip("\n").split("\t")
        if len(parts) < 3:
            continue
        nb[parts[0]].add(parts[2])
        nb[parts[2]].add(parts[0])
    return nb


def mutual_best(scores):
    best_l = {l: max(d.items(), key=lambda kv: (kv[1], kv[0]))[0] for l, d in scores.items() if d}
    best_r = {}
    for l, d in scores.items():
        for r, s in d.items():
            if r not in best_r or (s, l) > best_r[r]:
                best_r[r] = (s, l)
    return {(l, r) for l, r in best_l.items() if best_r.get(r, (None, None))[1] == l}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pair", required=True, help="directory with rel_triples_{1,2} and attr_triples_{1,2}")
    ap.add_argument("--out", required=True)
    ap.add_argument("--hops", type=int, default=0)
    ap.add_argument("--max-pairs-per-value", type=int, default=400)
    args = ap.parse_args()
    d = Path(args.pair)
    i1, i2 = read_attrs(d / "attr_triples_1"), read_attrs(d / "attr_triples_2")
    scores = defaultdict(lambda: defaultdict(float))
    for value, s1 in i1.items():
        s2 = i2.get(value)
        if not s2 or len(s1) * len(s2) > args.max_pairs_per_value:
            continue
        w = 1.0 / (len(s1) * len(s2))
        for x in s1:
            for y in s2:
                scores[x][y] += w
    if args.hops >= 1:
        nb1, nb2 = read_neighbours(d / "rel_triples_1"), read_neighbours(d / "rel_triples_2")
        struct = defaultdict(lambda: defaultdict(float))
        for x, y in mutual_best(scores):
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
    smax = max((s for dq in scores.values() for s in dq.values()), default=1.0)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as fh:
        for x in sorted(scores):
            for y in sorted(scores[x]):
                fh.write(f"{x}\t{y}\t{scores[x][y] / smax:.12g}\n")
    print(f"wrote {sum(len(v) for v in scores.values())} candidate links to {out}")


if __name__ == "__main__":
    main()
