#!/usr/bin/env python3
"""Brute force the compact structural KG pair: anchor entities that share a unique
literal value, then enumerate EVERY relation bijection and EVERY bijection of the
remaining entities, keeping the one that preserves the most triples.

This is the exhaustive search that the paper's candidate search exists to avoid.
It is only feasible because the gym's structural pair is tiny.
"""
from __future__ import annotations

import argparse
import itertools
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ttl_tools import parse_simple_ttl, write_pairs  # noqa: E402


def is_lit(x: str) -> bool:
    return x.startswith('"')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kg1"); ap.add_argument("--kg2"); ap.add_argument("--out")
    ap.add_argument("--max-configs", type=int, default=5_000_000)
    a = ap.parse_args()
    t1, t2 = parse_simple_ttl(a.kg1), parse_simple_ttl(a.kg2)
    e1 = sorted({s for s, _, _ in t1} | {o for _, _, o in t1 if not is_lit(o)})
    e2 = sorted({s for s, _, _ in t2} | {o for _, _, o in t2 if not is_lit(o)})
    r1 = sorted({p for _, p, _ in t1}); r2 = sorted({p for _, p, _ in t2})

    # literal anchors: a literal value carried by exactly one subject on each side
    lit_subj1, lit_subj2 = defaultdict(set), defaultdict(set)
    for s, _, o in t1:
        if is_lit(o):
            lit_subj1[o].add(s)
    for s, _, o in t2:
        if is_lit(o):
            lit_subj2[o].add(s)
    anchors = {}
    for lit, ss in lit_subj1.items():
        tt = lit_subj2.get(lit, set())
        if len(ss) == 1 and len(tt) == 1:
            anchors[next(iter(ss))] = next(iter(tt))
    used2 = set(anchors.values())
    u1 = [e for e in e1 if e not in anchors]
    u2 = [e for e in e2 if e not in used2]
    kg2 = set(t2)

    n_rel = len(list(itertools.permutations(r2, len(r1)))) if len(r1) <= len(r2) else 0
    n_ent = len(list(itertools.permutations(u2, len(u1)))) if len(u1) <= len(u2) else 0
    print(f"anchors={len(anchors)} unanchored={len(u1)}x{len(u2)} relation_maps={n_rel} entity_maps={n_ent}")
    if n_rel * max(n_ent, 1) > a.max_configs:
        raise SystemExit("search space too large for brute force")

    best = (-1, None, None)
    for rp in itertools.permutations(r2, len(r1)):
        rmap = dict(zip(r1, rp))
        for ep in itertools.permutations(u2, len(u1)) if u1 else [()]:
            emap = dict(anchors); emap.update(zip(u1, ep))
            score = 0
            for s, p, o in t1:
                o2 = o if is_lit(o) else emap.get(o)
                if (emap.get(s), rmap[p], o2) in kg2:
                    score += 1
            if score > best[0]:
                best = (score, dict(emap), dict(rmap))
    score, emap, rmap = best
    print(f"best preserved triples: {score} / {len(t1)}")
    write_pairs(a.out, set(emap.items()), set(rmap.items()))


if __name__ == "__main__":
    main()
