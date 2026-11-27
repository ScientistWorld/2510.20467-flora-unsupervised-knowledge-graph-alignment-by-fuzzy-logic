#!/usr/bin/env python3
"""Summarise the hardening runs: per-method train/test scores from the score files
the gym's own evaluators wrote, the raw weighted improvement over the reference
(Σ |coef| × improvement, before the rank's spread normalisation), and a paired
bootstrap CI of the test-F1 difference to the reference (same 15,000 gold pairs,
resampled jointly for both methods)."""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

ROOT = Path("/home/user")
EXP = "dw15k_alignment"


def decode(path: Path, kg1, kg2):
    scores = {}
    for line in path.open(encoding="utf-8"):
        p = line.rstrip("\n").split("\t")
        if len(p) >= 5 and p[1] == "owl:sameAs":
            l, r, s = p[0], p[2], float(p[4])
        elif len(p) == 3:
            l, r, s = p[0], p[1], float(p[2])
        else:
            continue
        if l in kg1 and r in kg2:
            row = scores.setdefault(l, {})
            row[r] = max(s, row.get(r, -1.0))
    col = {}
    for l, row in scores.items():
        for r, s in row.items():
            b = col.get(r)
            col[r] = (s, 1, l) if b is None or s > b[0] else ((s, b[1] + 1, b[2]) if s == b[0] else b)
    out = {}
    for l, row in scores.items():
        top = max(row.values())
        rs = [r for r, s in row.items() if s == top]
        if len(rs) == 1 and col[rs[0]][0] == top and col[rs[0]][1] == 1 and col[rs[0]][2] == l:
            out[l] = rs[0]
    return out


def f1_of(sample, gold, pred):
    tp = npred = 0
    for l in sample:
        r = pred.get(l)
        if r is not None:
            npred += 1
            tp += r == gold[l]
    p = tp / npred if npred else 0.0
    rec = tp / len(sample)
    return 2 * p * rec / (p + rec) if p + rec else 0.0


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", required=True)
    ap.add_argument("--test", required=True)
    ap.add_argument("--outputs", required=True, help="dir with <method>/dw15k_alignment/test.tsv")
    ap.add_argument("--kinds", required=True, help="json {method: kind}")
    ap.add_argument("--reference", default="flora")
    ap.add_argument("--boot", type=int, default=1000)
    a = ap.parse_args()
    ref_json = json.loads((ROOT / "scoring/reference.json").read_text())
    coefs = {m: abs(d["coefficient"]) for m, d in ref_json["experiments"][EXP]["metrics"].items()}
    hib = {m: d["higher_is_better"] for m, d in ref_json["experiments"][EXP]["metrics"].items()}
    tr = json.loads(Path(a.train).read_text())
    te = json.loads(Path(a.test).read_text())
    kinds = json.loads(Path(a.kinds).read_text())
    rtr, rte = tr["experiments"][EXP]["results"], te["experiments"][EXP]["results"]
    dte = te.get("_diagnostics", {}).get(EXP, {})
    gold = {}
    for line in (ROOT / "eval/test/gold/dw15k_v1_ent_links.tsv").open(encoding="utf-8"):
        l, r = line.rstrip("\n").split("\t")[:2]
        gold[l] = r
    kg1, kg2 = set(gold), set(gold.values())
    lefts = sorted(gold)
    rng = random.Random(0)
    samples = [[lefts[rng.randrange(len(lefts))] for _ in lefts] for _ in range(a.boot)]
    preds = {}
    for m in rte:
        f = Path(a.outputs) / m / EXP / "test.tsv"
        preds[m] = decode(f, kg1, kg2) if f.is_file() and dte.get(m, {}).get("status") == "ok" else {}
    ref_boot = [f1_of(s, gold, preds[a.reference]) for s in samples]
    ref = rte[a.reference]
    rows = []
    for m in sorted(rte, key=lambda k: -rte[k]["f1"]):
        t, v = rte[m], rtr.get(m)
        w = sum(coefs[k] * ((t[k] - ref[k]) if hib[k] else (ref[k] - t[k])) for k in coefs)
        if m == a.reference:
            ci = "-"
        else:
            diffs = sorted(f1_of(s, gold, preds[m]) - rb for s, rb in zip(samples, ref_boot))
            ci = f"[{diffs[int(0.025 * a.boot)]:+.4f}, {diffs[int(0.975 * a.boot) - 1]:+.4f}]"
        train = f"{v['precision']:.3f} / {v['recall']:.3f} / {v['f1']:.4f}" if v else "-"
        status = dte.get(m, {}).get("status", "?")
        rows.append(f"| `{m}` | {kinds.get(m, '')} | {train} | {t['precision']:.3f} / {t['recall']:.3f} / **{t['f1']:.4f}** "
                    f"| {t['f1'] - ref['f1']:+.4f} | {ci} | {w:+.4f} | {status} |")
    print("| method | kind | train P / R / F1 | test P / R / F1 | test ΔF1 | 95% paired-bootstrap CI of ΔF1 | weighted Δ | test status |")
    print("|---|---|---|---|---|---|---|---|")
    print("\n".join(rows))


if __name__ == "__main__":
    main()
