#!/usr/bin/env python3
"""Hand-written rule (shortcut probe): link a DBpedia entity to the unique Wikidata
entity carrying an attribute value equal to the entity's URI local name
(underscores -> spaces, parenthesised disambiguation dropped, case-folded)."""
from __future__ import annotations

import argparse
import re
import urllib.parse
from collections import Counter, defaultdict
from pathlib import Path


def norm(s: str) -> str:
    s = re.sub(r'"(@[a-z-]+)?(\^\^.*)?$', "", s.strip().strip('"'))
    s = s.replace("_", " ").lower()
    return re.sub(r"\s*\(.*?\)\s*", " ", s).strip()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pair", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    d = Path(a.pair)
    index = defaultdict(set)
    for line in (d / "attr_triples_2").open(encoding="utf-8"):
        p = line.rstrip("\n").split("\t", 2)
        if len(p) == 3:
            index[norm(p[2])].add(p[0])
    kg1 = set()
    for f in ("rel_triples_1", "attr_triples_1"):
        for line in (d / f).open(encoding="utf-8"):
            p = line.rstrip("\n").split("\t")
            kg1.add(p[0])
            if f.startswith("rel") and len(p) >= 3:
                kg1.add(p[2])
    links = []
    for e in sorted(kg1):
        cands = index.get(norm(urllib.parse.unquote(e.rsplit("/", 1)[-1])), set())
        if len(cands) == 1:
            links.append((e, next(iter(cands))))
    count = Counter(r for _, r in links)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as fh:
        for l, r in links:
            if count[r] == 1:
                fh.write(f"{l}\t{r}\t1.0\n")


if __name__ == "__main__":
    main()
