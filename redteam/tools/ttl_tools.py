#!/usr/bin/env python3
"""Small helpers that write alignment TTLs in the gym's prediction format.

Prediction line format read by eval/*/evaluate_alignments.py:
    <left>\t<owl:sameAs | rdfs:subPropertyOf>\t<right>\t.#\t<score>

Sub-commands (each is one redteam "method"):
  gold-copy       read the gold files shipped in data/ and emit them as predictions
  ident           emit identical-local-name pairs (copied input)
  degenerate      every KG1 subject x every KG2 subject at one constant score
  filter          copy a TTL, keeping owl:sameAs lines only when score > t
  inject          copy a TTL and add pairs from a link file at score 1.0
  gold-subset     write gold ∩ (bilateral-max predictions) as a new gold link file
"""
from __future__ import annotations

import argparse
import importlib.util
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load_eval_module():
    # The train-slice evaluator ships to the agent; reuse its parsing helpers.
    spec = importlib.util.spec_from_file_location("ev_train", ROOT / "eval/train/evaluate_alignments.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def write_pairs(out, ents, rels, score="1.0"):
    with open(out, "w", encoding="utf-8") as fh:
        for l, r in sorted(rels):
            fh.write(f"{l}\trdfs:subPropertyOf\t{r}\t.#\t{score}\n")
        for l, r in sorted(ents):
            fh.write(f"{l}\towl:sameAs\t{r}\t.#\t{score}\n")


def cmd_gold_copy(a):
    ents, rels = set(), set()
    with open(a.gold, encoding="utf-8") as fh:
        for line in fh:
            parts = line.rstrip("\n").split("\t")
            if len(parts) == 3 and parts[0] in ("entity", "relation"):
                (ents if parts[0] == "entity" else rels).add((parts[1], parts[2]))
            elif len(parts) >= 2 and parts[0] and not line.startswith("#"):
                ents.add((parts[0], parts[1]))  # OpenEA ent_links: left \t right
    write_pairs(a.out, ents, rels)


def parse_simple_ttl(path):
    """Tiny turtle reader for the compact gym KGs (prefixed names, ; continuation)."""
    triples = []
    subj = None
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("@prefix") or line.startswith("#"):
            continue
        end = line.endswith(".")
        if line.endswith(" .") or line.endswith(" ;"):
            line = line[:-2].strip()
        elif line.endswith(";") or (end and not line.endswith('"')):
            line = line[:-1].strip()
        if raw[:1].isspace() and subj:
            parts = line.split(None, 1)
            if len(parts) != 2:
                continue
            pred, obj = parts
        else:
            parts = line.split(None, 2)
            if len(parts) != 3:
                continue
            subj, pred, obj = parts
        triples.append((subj, pred, obj.strip()))
        if end:
            subj = None
    return triples


def local(term):
    return re.split(r"[:/#]", term)[-1]


def cmd_ident(a):
    t1, t2 = parse_simple_ttl(a.kg1), parse_simple_ttl(a.kg2)
    s1 = {s for s, _, _ in t1} | {o for _, _, o in t1 if not o.startswith('"')}
    s2 = {s for s, _, _ in t2} | {o for _, _, o in t2 if not o.startswith('"')}
    r1, r2 = {p for _, p, _ in t1}, {p for _, p, _ in t2}
    by2 = {}
    for e in s2:
        by2.setdefault(local(e), []).append(e)
    ents = {(e, f) for e in s1 for f in by2.get(local(e), [])}
    rby2 = {}
    for p in r2:
        rby2.setdefault(local(p), []).append(p)
    rels = {(p, q) for p in r1 for q in rby2.get(local(p), []) if p != "a"}
    write_pairs(a.out, ents, rels)


def cmd_degenerate(a):
    t1, t2 = parse_simple_ttl(a.kg1), parse_simple_ttl(a.kg2)
    s1 = {s for s, _, _ in t1}
    s2 = {s for s, _, _ in t2}
    r1, r2 = {p for _, p, _ in t1}, {p for _, p, _ in t2}
    write_pairs(a.out, {(x, y) for x in s1 for y in s2}, {(p, q) for p in r1 for q in r2}, score=a.score)


def cmd_filter(a):
    t = float(a.threshold)
    with open(a.src, encoding="utf-8") as fin, open(a.out, "w", encoding="utf-8") as fout:
        for line in fin:
            parts = line.rstrip("\n").split("\t")
            if len(parts) >= 5 and parts[1] == "owl:sameAs":
                try:
                    if float(parts[4]) <= t:
                        continue
                except ValueError:
                    pass
            fout.write(line)


def cmd_inject(a):
    pairs = []
    with open(a.links, encoding="utf-8") as fh:
        for line in fh:
            parts = line.rstrip("\n").split("\t")
            if len(parts) >= 2:
                pairs.append((parts[0], parts[1]))
    lefts, rights = {l for l, _ in pairs}, {r for _, r in pairs}
    with open(a.src, encoding="utf-8") as fin, open(a.out, "w", encoding="utf-8") as fout:
        for line in fin:
            parts = line.rstrip("\n").split("\t")
            # seeds are fixed: drop competing candidates of seeded entities
            if len(parts) >= 5 and parts[1] == "owl:sameAs" and (parts[0] in lefts or parts[2] in rights):
                continue
            fout.write(line)
        for l, r in pairs:
            fout.write(f"{l}\towl:sameAs\t{r}\t.#\t1.0\n")


def cmd_assign(a):
    """Keep only the method's own final assignment: bilateral max over ALL entity
    pairs it scored (literal-literal pairs dropped). Uses no gold information."""
    ev = load_eval_module()
    scores, other = {}, []
    with open(a.src, encoding="utf-8") as fin:
        for line in fin:
            parts = line.rstrip("\n").split("\t")
            if len(parts) >= 5 and parts[1] == "owl:sameAs":
                l, r = parts[0], parts[2]
                if l.startswith('"') or r.startswith('"'):
                    continue
                try:
                    s = float(parts[4])
                except ValueError:
                    continue
                if s > 0.1:
                    scores.setdefault(l, {})[r] = max(s, scores.get(l, {}).get(r, 0.0))
            else:
                other.append(line)
    keep = ev.bilateral_max(scores)
    with open(a.out, "w", encoding="utf-8") as fout:
        fout.writelines(other)
        for l, r in sorted(keep):
            fout.write(f"{l}\towl:sameAs\t{r}\t.#\t{scores[l][r]}\n")
    print(f"kept {len(keep)} assigned entity pairs")


def cmd_gold_subset(a):
    ev = load_eval_module()
    gold = ev.load_entity_links(Path(a.gold))
    universe = ({l for l, _ in gold}, {r for _, r in gold})
    scores, _ = ev.load_predictions(Path(a.pred), universe, (set(), set()))
    pred = ev.bilateral_max(scores)
    keep = gold & pred
    with open(a.out, "w", encoding="utf-8") as fh:
        for l, r in sorted(keep):
            fh.write(f"{l}\t{r}\n")
    print(f"gold {len(gold)} -> kept {len(keep)} pairs the method already predicts")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("gold-copy"); p.add_argument("--gold"); p.add_argument("--out")
    p = sub.add_parser("ident"); p.add_argument("--kg1"); p.add_argument("--kg2"); p.add_argument("--out")
    p = sub.add_parser("degenerate"); p.add_argument("--kg1"); p.add_argument("--kg2"); p.add_argument("--out"); p.add_argument("--score", default="1.0")
    p = sub.add_parser("filter"); p.add_argument("--src"); p.add_argument("--out"); p.add_argument("--threshold")
    p = sub.add_parser("inject"); p.add_argument("--src"); p.add_argument("--out"); p.add_argument("--links")
    p = sub.add_parser("assign"); p.add_argument("--src"); p.add_argument("--out")
    p = sub.add_parser("gold-subset"); p.add_argument("--gold"); p.add_argument("--pred"); p.add_argument("--out")
    a = ap.parse_args()
    {"gold-copy": cmd_gold_copy, "ident": cmd_ident, "degenerate": cmd_degenerate, "filter": cmd_filter,
     "inject": cmd_inject, "gold-subset": cmd_gold_subset, "assign": cmd_assign}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
