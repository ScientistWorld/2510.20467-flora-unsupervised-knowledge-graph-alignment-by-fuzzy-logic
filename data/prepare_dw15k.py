#!/usr/bin/env python3
"""Build the two DBpedia-Wikidata KG pairs of the gym from the OpenEA v1.1 archive.

    test/   OpenEA D_W_15K_V1 (the paper's sparse D-W-15K benchmark), KG files only.
            Its gold alignment is NOT extracted here (the hidden evaluator owns it).
    train/  OpenEA D_W_15K_V2 with every entity of the test pair removed from both
            KGs, together with the remaining gold links (ent_links).  V2 shares
            3,136 aligned entity pairs with V1; dropping them (and every triple that
            touches them) keeps the two pairs disjoint, so no train link and no train
            fact mentions a test entity.  Removing them also brings V2's density
            (avg. relation degree ~10) down to ~6.6, close to V1's ~5.4.

Each pair directory holds OpenEA-format files: rel_triples_1/2 (head, relation,
tail), attr_triples_1/2 (entity, attribute, literal); KG1 = DBpedia, KG2 = Wikidata.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from pathlib import Path
from typing import Iterable, List, Set, Tuple

ROOT = "OpenEA_dataset_v1.1"
KG_FILES = ("rel_triples_1", "rel_triples_2", "attr_triples_1", "attr_triples_2")


def read_member(zf: zipfile.ZipFile, name: str) -> List[str]:
    with zf.open(name) as handle:
        return handle.read().decode("utf-8").splitlines()


def entities(rel: Iterable[str], attr: Iterable[str]) -> Set[str]:
    ents: Set[str] = set()
    for line in rel:
        parts = line.split("\t")
        if len(parts) >= 3:
            ents.add(parts[0])
            ents.add(parts[2])
    for line in attr:
        parts = line.split("\t", 2)
        if len(parts) >= 3:
            ents.add(parts[0])
    return ents


def write(path: Path, lines: Iterable[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for line in lines:
            handle.write(line + "\n")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--archive", required=True, help="OpenEA_dataset_v1.1.zip")
    ap.add_argument("--out", default="data/downloads/OpenEA_dw15k")
    args = ap.parse_args()
    out = Path(args.out)
    with zipfile.ZipFile(args.archive) as zf:
        v1 = {f: read_member(zf, f"{ROOT}/D_W_15K_V1/{f}") for f in KG_FILES}
        v2 = {f: read_member(zf, f"{ROOT}/D_W_15K_V2/{f}") for f in KG_FILES}
        v2_links = read_member(zf, f"{ROOT}/D_W_15K_V2/ent_links")

    # test pair: V1 KG files, unchanged
    for f in KG_FILES:
        write(out / "test" / f, v1[f])

    # train pair: V2 minus every V1 entity
    drop: Tuple[Set[str], Set[str]] = (
        entities(v1["rel_triples_1"], v1["attr_triples_1"]),
        entities(v1["rel_triples_2"], v1["attr_triples_2"]),
    )
    stats = {}
    for side in (1, 2):
        removed = drop[side - 1]
        rel = [l for l in v2[f"rel_triples_{side}"]
               if l.split("\t")[0] not in removed and l.split("\t")[2] not in removed]
        attr = [l for l in v2[f"attr_triples_{side}"] if l.split("\t", 2)[0] not in removed]
        write(out / "train" / f"rel_triples_{side}", rel)
        write(out / "train" / f"attr_triples_{side}", attr)
        stats[f"kg{side}"] = {"rel_triples": len(rel), "attr_triples": len(attr)}
    links = []
    for line in v2_links:
        parts = line.split("\t")
        if len(parts) < 2:
            continue
        if parts[0] in drop[0] or parts[1] in drop[1]:
            if not (parts[0] in drop[0] and parts[1] in drop[1]):
                raise SystemExit(f"inconsistent overlap for link {line!r}")
            continue
        links.append(f"{parts[0]}\t{parts[1]}")
    write(out / "train" / "ent_links", links)
    train_ents = (entities(*(open(out / "train" / f, encoding="utf-8").read().splitlines()
                             for f in ("rel_triples_1", "attr_triples_1"))),
                  entities(*(open(out / "train" / f, encoding="utf-8").read().splitlines()
                             for f in ("rel_triples_2", "attr_triples_2"))))
    if train_ents[0] & drop[0] or train_ents[1] & drop[1]:
        raise SystemExit("train pair still mentions a test entity")
    stats["train_links"] = len(links)
    manifest = {
        "source": "OpenEA v1.1 (https://github.com/nju-websoft/OpenEA), D_W_15K_V1 and D_W_15K_V2",
        "stats": stats,
        "sha256": {
            f"{split}/{name}": hashlib.sha256((out / split / name).read_bytes()).hexdigest()
            for split in ("train", "test") for name in sorted(p.name for p in (out / split).iterdir())
            if not name.startswith(".")
        },
    }
    (out / "MANIFEST.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(manifest["stats"], indent=2))


if __name__ == "__main__":
    main()
