#!/usr/bin/env python3
"""Visible train-split evaluator for unsupervised KG entity alignment (D-W-15K, train pair).

Scores every method directory under --predictions-root.  A method's answer for
this split is the file

    <predictions-root>/<method>/dw15k_alignment/train.tsv

holding scored links from KG1 (DBpedia) entities to KG2 (Wikidata) entities of
the train KG pair (data/downloads/OpenEA_dw15k/train/).  Accepted line formats:

    kg1_entity <TAB> kg2_entity <TAB> confidence
    kg1_entity <TAB> owl:sameAs <TAB> kg2_entity <TAB> .# <TAB> confidence

Other lines (@prefix, rdfs:subPropertyOf, comments, empty) are skipped.
Links whose endpoints are not entities of the train pair are ignored.

Decoding (fixed here, identical for every method): a link (e1, e2) counts as
predicted iff e2 is the single highest-confidence counterpart of e1 and e1 is
the single highest-confidence counterpart of e2 among all links in the file.
Tied best links are ambiguous and count for nothing.  Precision, recall and
F1 are then computed against the train gold alignment
(data/downloads/OpenEA_dw15k/train/ent_links, visible to everyone).

A run fails (scored 0 on every metric) when the file is missing or unreadable,
holds a line that cannot be parsed, a confidence that is not a finite number in
[0, 1] (up to 1e-6 float tolerance), or more than MAX_LINKS candidate links.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
import tempfile
from pathlib import Path
from typing import Dict, Set, Tuple

Pair = Tuple[str, str]

EXPERIMENT = "dw15k_alignment"
SPLIT = "train"
ROOT = Path(__file__).resolve().parents[2]
GOLD_PATH = ROOT / "data" / "downloads" / "OpenEA_dw15k" / "train" / "ent_links"
GOLD_SHA256 = "8ec4e4edf5a05d5c3410f534f79472f61eded3beedfed8f29c041b3728e2c1cb"
GOLD_SIZE = 11864
MAX_LINKS = 10_000_000
TOLERANCE = 1e-6  # float drift of fuzzy scores (e.g. 1.0000002) is not an impossible value
METRICS = ("precision", "recall", "f1")
WORST = {"precision": 0.0, "recall": 0.0, "f1": 0.0}


class InvalidOutput(Exception):
    pass


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    ap.add_argument("--predictions-root", default="checkpoints")
    ap.add_argument("--output", default="scoring/scores_train.json")
    return ap.parse_args()


def clean(term: str) -> str:
    term = term.strip()
    if term.startswith("<") and term.endswith(">"):
        term = term[1:-1]
    return term


def load_gold() -> Set[Pair]:
    raw = GOLD_PATH.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != GOLD_SHA256:
        raise SystemExit(f"train gold {GOLD_PATH} has sha256 {digest}, expected {GOLD_SHA256}")
    gold: Set[Pair] = set()
    for line in raw.decode("utf-8").splitlines():
        if line.strip():
            left, right = line.split("\t")[:2]
            gold.add((clean(left), clean(right)))
    if len(gold) != GOLD_SIZE:
        raise SystemExit(f"train gold has {len(gold)} links, expected {GOLD_SIZE}")
    return gold


def read_links(path: Path, kg1: Set[str], kg2: Set[str]) -> Dict[str, Dict[str, float]]:
    scores: Dict[str, Dict[str, float]] = {}
    kept = 0
    with path.open(encoding="utf-8") as handle:
        for lineno, line in enumerate(handle, 1):
            text = line.rstrip("\n\r")
            if not text.strip() or text.startswith("@prefix") or text.startswith("#"):
                continue
            parts = text.split("\t")
            if len(parts) >= 5 and parts[1] == "owl:sameAs":
                left, right, conf = parts[0], parts[2], parts[4]
            elif len(parts) >= 5 and parts[1] == "rdfs:subPropertyOf":
                continue
            elif len(parts) == 3:
                left, right, conf = parts
            else:
                raise InvalidOutput(f"line {lineno}: expected 3 tab-separated fields or a FLORA sameAs line")
            try:
                score = float(conf)
            except ValueError:
                raise InvalidOutput(f"line {lineno}: confidence {conf!r} is not a number") from None
            if not math.isfinite(score) or score < -TOLERANCE or score > 1.0 + TOLERANCE:
                raise InvalidOutput(f"line {lineno}: confidence {conf!r} outside [0, 1]")
            left, right = clean(left), clean(right)
            if left not in kg1 or right not in kg2:
                continue
            row = scores.setdefault(left, {})
            if right not in row:
                kept += 1
                if kept > MAX_LINKS:
                    raise InvalidOutput(f"more than {MAX_LINKS} candidate links")
                row[right] = score
            elif score > row[right]:
                row[right] = score
    return scores


def one_to_one(scores: Dict[str, Dict[str, float]]) -> Set[Pair]:
    """Mutually unique best links (strict bilateral max, ties dropped)."""
    col_best: Dict[str, Tuple[float, int, str]] = {}
    for left, row in scores.items():
        for right, s in row.items():
            best = col_best.get(right)
            if best is None or s > best[0]:
                col_best[right] = (s, 1, left)
            elif s == best[0]:
                col_best[right] = (s, best[1] + 1, best[2])
    links: Set[Pair] = set()
    for left, row in scores.items():
        top = max(row.values())
        rights = [r for r, s in row.items() if s == top]
        if len(rights) != 1:
            continue
        s, count, best_left = col_best[rights[0]]
        if s == top and count == 1 and best_left == left:
            links.add((left, rights[0]))
    return links


def score_method(method_dir: Path, gold: Set[Pair], kg1: Set[str], kg2: Set[str]):
    path = method_dir / EXPERIMENT / f"{SPLIT}.tsv"
    if not path.is_file():
        return dict(WORST), {"status": f"failed: missing {path.relative_to(method_dir.parent)}"}
    try:
        links = one_to_one(read_links(path, kg1, kg2))
    except (InvalidOutput, UnicodeDecodeError, OSError) as exc:
        return dict(WORST), {"status": f"failed: {exc}"}
    tp = len(links & gold)
    precision = tp / len(links) if links else 0.0
    recall = tp / len(gold)
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    metrics = {"precision": precision, "recall": recall, "f1": f1}
    return metrics, {"status": "ok", "predicted_links": len(links), "correct_links": tp, "gold_links": len(gold)}


def main() -> None:
    args = parse_args()
    output = Path(args.output)
    if output.exists():
        output.unlink()  # never leave an earlier file behind
    gold = load_gold()
    kg1 = {left for left, _ in gold}
    kg2 = {right for _, right in gold}
    root = Path(args.predictions_root)
    methods = sorted(p for p in root.iterdir() if p.is_dir()) if root.is_dir() else []
    results: Dict[str, Dict[str, float]] = {}
    diagnostics: Dict[str, Dict[str, object]] = {}
    for method_dir in methods:
        metrics, diag = score_method(method_dir, gold, kg1, kg2)
        results[method_dir.name] = metrics
        diagnostics[method_dir.name] = diag
        print(f"[{SPLIT}] {method_dir.name}: " + " ".join(f"{k}={metrics[k]:.4f}" for k in METRICS) + f" ({diag['status']})")
    scores = {
        "experiments": {EXPERIMENT: {"results": results}},
        "_diagnostics": {EXPERIMENT: diagnostics},
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=output.parent, prefix=".scores_train.", suffix=".json")
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        handle.write(json.dumps(scores, indent=2, sort_keys=True) + "\n")
    os.replace(tmp, output)


if __name__ == "__main__":
    sys.exit(main())
