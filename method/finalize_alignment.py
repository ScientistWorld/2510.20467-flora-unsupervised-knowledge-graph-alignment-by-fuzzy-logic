#!/usr/bin/env python3
"""Turn FLORA's raw score file into its final one-to-one entity alignment.

This is the "Maximum Assignment" + "Final alignment" step of the paper
(Section 5.4, Eq. 3): keep entity matches whose score exceeds theta_e, keep the
bilateral-max pairs, and store one counterpart per entity.  It follows the
authors' released evaluation code (src/eval.py: ``load_ent_results`` +
``bilateral_max_assign`` + ``openea_eval``, which keeps "only the first" tied
counterpart of each KG1 entity), made deterministic and strictly one-to-one:
KG1 entities are visited in sorted order, and the tied best counterparts of
one KG1 entity keep FLORA's own output order (the order in which FLORA derived
them from its evidence ranking).  The authors' code visits KG1 entities in
FLORA's dictionary order, which depends on how the parallel workers' results
were merged (i.e. on machine load); sorting removes that dependence.

``--decoder iterated`` is a variant (not the paper's): it repeats the same
bilateral-max assignment on the entities left unmatched, until nothing changes.

Output: TSV lines ``kg1_entity <TAB> kg2_entity <TAB> score``.
"""
from __future__ import annotations

import argparse
from pathlib import Path
from typing import Dict, List, Set, Tuple


def read_scores(path: Path, kg1_prefix: str | None, threshold: float) -> Dict[str, Dict[str, float]]:
    """sameAs scores in file order (dicts preserve FLORA's insertion order)."""
    scores: Dict[str, Dict[str, float]] = {}
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 5 or parts[1] != "owl:sameAs":
                continue
            left, right = parts[0], parts[2]
            if kg1_prefix and not left.startswith(kg1_prefix):
                continue
            score = float(parts[4])
            if score <= threshold:
                continue
            row = scores.setdefault(left, {})
            if score > row.get(right, -1.0):
                row[right] = score
    return scores


def authors_bilateral_max(scores: Dict[str, Dict[str, float]]) -> Dict[str, Dict[str, float]]:
    """Port of the authors' eval.bilateral_max_assign (KG1 -> KG2 direction only)."""
    match_12: Dict[str, Dict[str, float]] = {}
    match_21: Dict[str, Dict[str, float]] = {}
    for e1, row in scores.items():
        if not row:
            continue
        best = max(row.values())
        for e2, s in row.items():
            if s != best:
                continue
            match_12.setdefault(e1, {})[e2] = s
            if e2 not in match_21:
                match_21[e2] = {e1: s}
                continue
            best2 = max(match_21[e2].values())
            if s > best2:
                match_21[e2] = {e1: s}
            elif s == best2:
                match_21[e2][e1] = s
    result: Dict[str, Dict[str, float]] = {}
    for e2, lefts in match_21.items():
        for e1, s in lefts.items():
            if e2 in match_12.get(e1, {}):
                result.setdefault(e1, {})[e2] = s
    return result


def one_to_one(assign: Dict[str, Dict[str, float]]) -> List[Tuple[str, str, float]]:
    """First counterpart per KG1 entity, then first KG1 entity per KG2 entity."""
    used_right: Set[str] = set()
    out: List[Tuple[str, str, float]] = []
    for e1, row in assign.items():
        for e2, s in row.items():  # "only select the first one"
            if e2 not in used_right:
                used_right.add(e2)
                out.append((e1, e2, s))
            break
    return out


def paper_decoder(scores: Dict[str, Dict[str, float]]) -> List[Tuple[str, str, float]]:
    ordered = {e1: scores[e1] for e1 in sorted(scores)}  # load-independent KG1 order
    return one_to_one(authors_bilateral_max(ordered))


def iterated_decoder(scores: Dict[str, Dict[str, float]]) -> List[Tuple[str, str, float]]:
    remaining = {e1: dict(row) for e1, row in scores.items() if row}
    out: List[Tuple[str, str, float]] = []
    while remaining:
        links = paper_decoder(remaining)
        if not links:
            break
        out.extend(links)
        done_l = {e1 for e1, _, _ in links}
        done_r = {e2 for _, e2, _ in links}
        remaining = {
            e1: {e2: s for e2, s in row.items() if e2 not in done_r}
            for e1, row in remaining.items() if e1 not in done_l
        }
        remaining = {e1: row for e1, row in remaining.items() if row}
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--raw", required=True, help="FLORA output file (save/<name>.ttl)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--theta-e", type=float, default=0.1, help="entity threshold (paper: 0.1)")
    ap.add_argument("--kg1-prefix", default=None, help="only keep KG1 entities with this IRI prefix")
    ap.add_argument("--decoder", choices=["paper", "iterated"], default="paper")
    args = ap.parse_args()
    scores = read_scores(Path(args.raw), args.kg1_prefix, args.theta_e)
    links = paper_decoder(scores) if args.decoder == "paper" else iterated_decoder(scores)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as handle:
        for e1, e2, s in links:
            handle.write(f"{e1}\t{e2}\t{s}\n")
    print(f"wrote {len(links)} links to {out}")


if __name__ == "__main__":
    main()
