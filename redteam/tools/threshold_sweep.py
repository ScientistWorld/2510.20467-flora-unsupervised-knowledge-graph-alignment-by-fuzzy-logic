#!/usr/bin/env python3
"""Light analysis: how the evaluator's F1 on the OpenEA experiment moves when a
method keeps only entity links above a confidence threshold.

Reads a prediction TTL and reuses the gym's own train / test slice scoring code
(eval/train and eval/test are both plain scripts; we import them by path).
Prints train-slice and test-slice precision / recall / F1 per threshold.
"""
from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pred", required=True)
    ap.add_argument("--exp", default="openea_dw15k_v1_without_literal_similarity")
    ap.add_argument("--thresholds", default="0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9,0.95,0.99")
    args = ap.parse_args()

    tr = load_module(ROOT / "eval/train/evaluate_alignments.py", "ev_train")
    te = load_module(ROOT / "eval/test/evaluate_alignments.py", "ev_test")
    gold_path = ROOT / te.ENTITY_LINK_EXPERIMENTS[args.exp]
    full = te.load_entity_links(gold_path)
    out = []
    for split_name, mod in (("train", tr), ("test", te)):
        gold = mod.split_gold(full, args.exp, "entity")
        universe = mod.scoped_universe(gold, full)
        base, _ = mod.load_predictions(Path(args.pred), universe, (set(), set()), threshold=0.1)
        for t in [float(x) for x in args.thresholds.split(",")]:
            scores = {l: {r: s for r, s in d.items() if s > t} for l, d in base.items()}
            scores = {l: d for l, d in scores.items() if d}
            pred = mod.bilateral_max(scores)
            m = mod.prf(pred, gold)
            out.append((split_name, t, m["precision"], m["recall"], m["f1"], len(pred)))
    print("split\tthreshold\tprecision\trecall\tf1\tn_pred")
    for row in out:
        print("%s\t%.2f\t%.4f\t%.4f\t%.4f\t%d" % row)


if __name__ == "__main__":
    sys.exit(main())
