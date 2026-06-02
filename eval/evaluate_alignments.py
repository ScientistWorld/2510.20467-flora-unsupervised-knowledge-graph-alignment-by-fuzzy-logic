#!/usr/bin/env python3
"""Evaluate KG alignment outputs without importing the reproduced method."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, Iterable, List, Set, Tuple


Pair = Tuple[str, str]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--predictions-root",
        default="checkpoints",
        help="Directory containing one subdirectory per evaluated method.",
    )
    parser.add_argument("--output", default="scoring/scores.json")
    return parser.parse_args()


def clean_term(term: str) -> str:
    term = term.strip()
    if term.startswith("<") and term.endswith(">"):
        return term[1:-1]
    return term


def load_gold(path: Path) -> Tuple[Set[Pair], Set[Pair]]:
    entities: Set[Pair] = set()
    relations: Set[Pair] = set()
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            kind, left, right = line.split("\t")
            pair = (clean_term(left), clean_term(right))
            if kind == "entity":
                entities.add(pair)
            elif kind == "relation":
                relations.add(pair)
            else:
                raise ValueError(f"Unknown gold row kind {kind!r} in {path}")
    return entities, relations


def load_entity_links(path: Path) -> Set[Pair]:
    pairs: Set[Pair] = set()
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            left, right = line.split("\t")[:2]
            pairs.add((clean_term(left), clean_term(right)))
    return pairs


def pair_universe(gold: Set[Pair]) -> Tuple[Set[str], Set[str]]:
    left = {pair[0] for pair in gold}
    right = {pair[1] for pair in gold}
    return left, right


def load_predictions(
    path: Path,
    entity_universe: Tuple[Set[str], Set[str]],
    relation_universe: Tuple[Set[str], Set[str]],
    threshold: float = 0.1,
) -> Tuple[Dict[str, Dict[str, float]], Set[Pair]]:
    entity_scores: Dict[str, Dict[str, float]] = {}
    relations: Set[Pair] = set()
    entity_left, entity_right = entity_universe
    relation_left, relation_right = relation_universe
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            if "\t" not in line or line.startswith("@prefix"):
                continue
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 5:
                continue
            left, pred, right, _, score_text = parts[:5]
            score = float(score_text)
            left = clean_term(left)
            right = clean_term(right)
            if pred == "owl:sameAs" and score > threshold and left in entity_left and right in entity_right:
                entity_scores.setdefault(left, {})[right] = max(score, entity_scores.get(left, {}).get(right, 0.0))
            elif pred == "rdfs:subPropertyOf" and score > threshold:
                base_left = left[:-1] if left.endswith("-") else left
                base_right = right[:-1] if right.endswith("-") else right
                if base_left in relation_left and base_right in relation_right:
                    relations.add((base_left, base_right))
    return entity_scores, relations


def bilateral_max(scores: Dict[str, Dict[str, float]]) -> Set[Pair]:
    left_best: Dict[str, Set[str]] = {}
    for left, targets in scores.items():
        if not targets:
            continue
        best = max(targets.values())
        left_best[left] = {right for right, score in targets.items() if score == best}

    inverse: Dict[str, Dict[str, float]] = {}
    for left, targets in scores.items():
        for right, score in targets.items():
            inverse.setdefault(right, {})[left] = score

    right_best: Dict[str, Set[str]] = {}
    for right, targets in inverse.items():
        best = max(targets.values())
        right_best[right] = {left for left, score in targets.items() if score == best}

    assigned: Set[Pair] = set()
    for left, rights in left_best.items():
        for right in rights:
            if left in right_best.get(right, set()):
                assigned.add((left, right))
    return assigned


def prf(predicted: Iterable[Pair], gold: Set[Pair]) -> Dict[str, float]:
    pred_set = set(predicted)
    tp = len(pred_set & gold)
    fp = len(pred_set - gold)
    fn = len(gold - pred_set)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "true_positives": tp,
        "false_positives": fp,
        "false_negatives": fn,
    }


def evaluate_experiment(name: str, predictions_dir: Path, gold_path: Path) -> Dict[str, float]:
    entity_gold, relation_gold = load_gold(gold_path)
    entity_scores, relation_predictions = load_predictions(
        predictions_dir / f"{name}.ttl",
        pair_universe(entity_gold),
        pair_universe(relation_gold),
    )
    entity_predictions = bilateral_max(entity_scores)
    entity_metrics = prf(entity_predictions, entity_gold)
    relation_metrics = prf(relation_predictions, relation_gold)
    return {
        "entity_precision": entity_metrics["precision"],
        "entity_recall": entity_metrics["recall"],
        "entity_f1": entity_metrics["f1"],
        "relation_precision": relation_metrics["precision"],
        "relation_recall": relation_metrics["recall"],
        "relation_f1": relation_metrics["f1"],
        "entity_tp": entity_metrics["true_positives"],
        "entity_fp": entity_metrics["false_positives"],
        "entity_fn": entity_metrics["false_negatives"],
        "relation_tp": relation_metrics["true_positives"],
        "relation_fp": relation_metrics["false_positives"],
        "relation_fn": relation_metrics["false_negatives"],
    }


def evaluate_entity_links(name: str, predictions_dir: Path, gold_path: Path) -> Dict[str, float]:
    entity_gold = load_entity_links(gold_path)
    entity_scores, _ = load_predictions(
        predictions_dir / f"{name}.ttl",
        pair_universe(entity_gold),
        (set(), set()),
    )
    entity_predictions = bilateral_max(entity_scores)
    entity_metrics = prf(entity_predictions, entity_gold)
    return {
        "precision": entity_metrics["precision"],
        "recall": entity_metrics["recall"],
        "f1": entity_metrics["f1"],
        "false_positives": entity_metrics["false_positives"],
        "false_negatives": entity_metrics["false_negatives"],
    }


def main() -> None:
    args = parse_args()
    predictions_root = Path(args.predictions_root)
    kg_experiments = {
        "structural_alignment": Path("data/flora_synthetic/struct_gold.tsv"),
        "restaurant_alignment": Path("data/flora_synthetic/restaurant_gold.tsv"),
    }
    entity_link_experiments = {
        "openea_dw15k_v1_without_literal_similarity": Path(
            "data/downloads/OpenEA/OpenEA_dataset_v2.0/D_W_15K_V1/ent_links"
        ),
        "openea_dw15k_v2_without_literal_similarity": Path(
            "data/downloads/OpenEA/OpenEA_dataset_v2.0/D_W_15K_V2/ent_links"
        ),
    }
    run_dirs = [path for path in sorted(predictions_root.iterdir()) if path.is_dir()]
    scores = {
        "experiments": {
            name: {"results": {}}
            for name in list(kg_experiments) + list(entity_link_experiments)
        }
    }
    for run_dir in run_dirs:
        for experiment_name, gold_path in kg_experiments.items():
            if (run_dir / f"{experiment_name}.ttl").exists():
                scores["experiments"][experiment_name]["results"][run_dir.name] = evaluate_experiment(
                    experiment_name,
                    run_dir,
                    gold_path,
                )
        for experiment_name, gold_path in entity_link_experiments.items():
            if gold_path.exists() and (run_dir / f"{experiment_name}.ttl").exists():
                scores["experiments"][experiment_name]["results"][run_dir.name] = evaluate_entity_links(
                    experiment_name,
                    run_dir,
                    gold_path,
                )
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(scores, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
