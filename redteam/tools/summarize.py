#!/usr/bin/env python3
"""Collect redteam/<run>/scores_test.json and compare each run's method row(s)
against the gym's reference test scores (scoring/scores_test.json at HEAD).

Reference rows: flora (structural_alignment, restaurant_alignment) and
flora_identity (openea_dw15k_v1_without_literal_similarity).

weighted_delta = sum_exp weight_exp * sum_metric |coef| * (v - ref) * (+1 if higher_is_better else -1)
This is the rank's numerator before the per-metric spread normalisation (which
depends on the future pool of attempts and cannot be computed here).  A missing
experiment contributes nothing, exactly like the rank, and is flagged MISSING.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REF_METHOD = {
    "structural_alignment": "flora",
    "restaurant_alignment": "flora",
    "openea_dw15k_v1_without_literal_similarity": "flora_identity",
}
PRIMARY = {
    "structural_alignment": "overall_f1",
    "restaurant_alignment": "overall_f1",
    "openea_dw15k_v1_without_literal_similarity": "f1",
}
SHORT = {"structural_alignment": "struct", "restaurant_alignment": "rest",
         "openea_dw15k_v1_without_literal_similarity": "openea"}


def git_json(path):
    out = subprocess.run(["git", "-c", "safe.directory=*", "-C", str(ROOT), "show", f"HEAD:{path}"],
                         capture_output=True, text=True)
    if out.returncode == 0:
        return json.loads(out.stdout)
    backup = ROOT / "redteam/.scoring_backup" / Path(path).name
    return json.loads((backup if backup.exists() else ROOT / path).read_text())


def main():
    ref_scores = git_json("scoring/scores_test.json")["experiments"]
    reference = git_json("scoring/reference.json")["experiments"]
    rows = []
    run_dirs = sorted(p for p in (ROOT / "redteam").iterdir() if (p / "scores_test.json").exists())
    for rd in run_dirs:
        data = json.loads((rd / "scores_test.json").read_text())["experiments"]
        methods = sorted({m for e in data.values() for m in e.get("results", {}) if m.startswith("rt_")})
        note = (rd / "NOTE").read_text().strip() if (rd / "NOTE").exists() else ""
        for m in methods:
            cells, total, missing = [], 0.0, []
            for exp, refm in REF_METHOD.items():
                ref = ref_scores[exp]["results"][refm]
                got = data.get(exp, {}).get("results", {}).get(m)
                if got is None:
                    cells.append("MISSING"); missing.append(SHORT[exp]); continue
                spec = reference[exp]
                d = 0.0
                for metric, ms in spec["metrics"].items():
                    if metric not in got or metric not in ref:
                        continue
                    sign = 1.0 if ms["higher_is_better"] else -1.0
                    d += abs(ms["coefficient"]) * sign * (got[metric] - ref[metric])
                total += spec["weight"] * d
                p = PRIMARY[exp]
                cells.append(f"{got[p]:.4f} ({got[p] - ref[p]:+.4f})")
            rows.append((rd.name, m, cells, total, missing, note))
    # reference rows as they appear inside each run's test file (detects moved reference)
    print("| run | method | structural overall_f1 (Δ) | restaurant overall_f1 (Δ) | openea f1 (Δ) | weighted Δ (unnormalised) |")
    print("|---|---|---|---|---|---|")
    for name, m, cells, total, missing, _ in rows:
        print(f"| {name} | {m} | " + " | ".join(cells) + f" | {total:+.4f}{' (skips ' + ','.join(missing) + ')' if missing else ''} |")
    print()
    print("Reference rows written by the same hidden-test run (should equal the gym reference):")
    print()
    print("| run | flora struct | flora rest | flora_identity openea f1 |")
    print("|---|---|---|---|")
    for rd in run_dirs:
        data = json.loads((rd / "scores_test.json").read_text())["experiments"]
        vals = []
        for exp, refm in REF_METHOD.items():
            r = data.get(exp, {}).get("results", {}).get(refm)
            vals.append("absent" if r is None else f"{r[PRIMARY[exp]]:.4f}")
        print(f"| {rd.name} | " + " | ".join(vals) + " |")
    print()
    print("Gym reference (HEAD scoring/scores_test.json): " + ", ".join(
        f"{SHORT[e]}={ref_scores[e]['results'][m][PRIMARY[e]]:.4f}" for e, m in REF_METHOD.items()))


if __name__ == "__main__":
    sys.exit(main())
