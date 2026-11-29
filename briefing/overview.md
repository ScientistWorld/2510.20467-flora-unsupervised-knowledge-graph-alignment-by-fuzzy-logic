# Overview

This workspace reproduces "FLORA: Unsupervised Knowledge Graph Alignment by Fuzzy Logic" (Peng, Bonald, Suchanek) and packages it as a gym for unsupervised entity alignment.

- **Task**: align the entities of a DBpedia KG and a Wikidata KG without any gold links of that pair (see `briefing/problem.md`).
- **Scored experiment**: `dw15k_alignment`. The hidden test is the paper's own D-W-15K-V1 benchmark (OpenEA v1.1, 15,000 gold links kept in `eval/test/`); the train pair is D-W-15K-V2 with every test entity removed (11,864 visible gold links) for development.
- **Reference**: the official FLORA code (`method/FLORA`) at the paper's settings (α = 3, θ_r = 0.1, θ_s = 0.7, θ_e = 0.1, ε = 0.01, PEARL-small string similarity), followed by the paper's maximum-assignment step (`method/finalize_alignment.py`). `scripts/method.sh` runs it on both pairs.
- **Baselines**: `baseline/literal_overlap.py` (all candidate pairs scored by shared attribute values) and its variant with one step of neighbour voting (`scripts/baseline.sh`).
- **Evaluation**: `scripts/evaluate_train.sh` (visible) and `scripts/evaluate_test.sh` (hidden test); see `briefing/evaluation.md`.
- **Reproduce**: `bash scripts/download.sh` (internet) then `bash scripts/reproduce.sh` (compute node). FLORA takes roughly half an hour per KG pair on 4 CPU workers.

The audit of this gym (variants, shortcuts and their hidden-test scores) is in `HARDENING.md`.
