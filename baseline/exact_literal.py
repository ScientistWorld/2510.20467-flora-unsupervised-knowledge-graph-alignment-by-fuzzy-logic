#!/usr/bin/env python3
"""Simple method-agnostic baseline for the KG alignment gym."""

from __future__ import annotations

import argparse
import re
from collections import defaultdict
from pathlib import Path
from typing import Dict, Iterable, List, Set, Tuple


Triple = Tuple[str, str, str]


PREFIX_RE = re.compile(r"@prefix\s+([^:]+):\s+<([^>]+)>")
LITERAL_RE = re.compile(r'"([^"]*)"')


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--kg1", required=True)
    parser.add_argument("--kg2", required=True)
    parser.add_argument("--output", required=True)
    return parser.parse_args()


def expand(term: str, prefixes: Dict[str, str]) -> str:
    term = term.strip()
    if term.startswith("<") and term.endswith(">"):
        return term[1:-1]
    if term.startswith('"'):
        match = LITERAL_RE.match(term)
        return match.group(1).lower() if match else term
    return term


def parse_ttl(path: Path) -> Tuple[List[Triple], Set[str]]:
    prefixes: Dict[str, str] = {}
    triples: List[Triple] = []
    subjects: Set[str] = set()
    current_subject = ""
    current_predicate = ""
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        prefix_match = PREFIX_RE.match(line)
        if prefix_match:
            prefixes[prefix_match.group(1)] = prefix_match.group(2)
            continue
        if line.endswith("."):
            line = line[:-1].strip()
            terminal = True
        else:
            terminal = False
        if line.endswith(";"):
            line = line[:-1].strip()
        parts = line.split(None, 2)
        if len(parts) == 3:
            current_subject = expand(parts[0], prefixes)
            current_predicate = expand(parts[1], prefixes)
            obj = expand(parts[2], prefixes)
        elif len(parts) == 2 and current_subject:
            current_predicate = expand(parts[0], prefixes)
            obj = expand(parts[1], prefixes)
        else:
            continue
        subjects.add(current_subject)
        triples.append((current_subject, current_predicate, obj))
        if terminal:
            current_subject = ""
            current_predicate = ""
    return triples, subjects


def local_name(uri: str) -> str:
    return re.split(r"[/#]", uri.rstrip("/#"))[-1].lower()


def normalize_literal(value: str) -> str:
    digits = re.sub(r"\D", "", value)
    if len(digits) >= 7:
        return digits
    return " ".join(value.lower().split())


def literal_index(triples: Iterable[Triple], subjects: Set[str]) -> Dict[str, Set[str]]:
    index: Dict[str, Set[str]] = defaultdict(set)
    for subj, _, obj in triples:
        if obj in subjects:
            continue
        index[normalize_literal(obj)].add(subj)
    return index


def main() -> None:
    args = parse_args()
    kg1_triples, kg1_subjects = parse_ttl(Path(args.kg1))
    kg2_triples, kg2_subjects = parse_ttl(Path(args.kg2))
    index1 = literal_index(kg1_triples, kg1_subjects)
    index2 = literal_index(kg2_triples, kg2_subjects)
    pairs: Set[Tuple[str, str]] = set()
    for literal in set(index1) & set(index2):
        for left in index1[literal]:
            for right in index2[literal]:
                pairs.add((left, right))

    rel1 = {pred for _, pred, _ in kg1_triples}
    rel2 = {pred for _, pred, _ in kg2_triples}
    rel_pairs = {(left, right) for left in rel1 for right in rel2 if local_name(left) == local_name(right)}

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8") as handle:
        for left, right in sorted(rel_pairs):
            handle.write(f"{left}\trdfs:subPropertyOf\t{right}\t.#\t1.0\n")
        for left, right in sorted(pairs):
            handle.write(f"{left}\towl:sameAs\t{right}\t.#\t1.0\n")


if __name__ == "__main__":
    main()
