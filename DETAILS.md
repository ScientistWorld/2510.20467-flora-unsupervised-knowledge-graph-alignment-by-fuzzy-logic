# Overview

This workspace reproduces "FLORA: Unsupervised Knowledge Graph Alignment by Fuzzy Logic" (Peng, Bonald, Suchanek) and packages it as a gym for unsupervised entity alignment.

- **Task**: align the entities of a DBpedia KG and a Wikidata KG without any gold links of that pair (see `briefing/problem.md`).
- **Scored experiment**: `dw15k_alignment`. The hidden test is the paper's own D-W-15K-V1 benchmark (OpenEA v1.1, 15,000 gold links kept in `eval/test/`); the train pair is D-W-15K-V2 with every test entity removed (11,864 visible gold links) for development.
- **Reference**: the official FLORA code (`method/FLORA`) at the paper's settings (α = 3, θ_r = 0.1, θ_s = 0.7, θ_e = 0.1, ε = 0.01, PEARL-small string similarity), followed by the paper's maximum-assignment step (`method/finalize_alignment.py`). `scripts/method.sh` runs it on both pairs.
- **Baselines**: `baseline/literal_overlap.py` (all candidate pairs scored by shared attribute values) and its variant with one step of neighbour voting (`scripts/baseline.sh`).
- **Evaluation**: `scripts/evaluate_train.sh` (visible) and `scripts/evaluate_test.sh` (hidden test); see `briefing/evaluation.md`.
- **Reproduce**: `bash scripts/download.sh` (internet) then `bash scripts/reproduce.sh` (compute node). FLORA takes roughly half an hour per KG pair on 4 CPU workers.

The audit of this gym (variants, shortcuts and their hidden-test scores) is in `HARDENING.md`.

---

# Problem Definition

## Research Question

Unsupervised knowledge graph (KG) alignment: given two KGs built independently (here a DBpedia KG and a Wikidata KG), find which entity of one graph denotes the same real-world thing as which entity of the other graph, without being given any aligned example pairs for the graphs being aligned.

Each KG is a set of relation triples (head entity, relation, tail entity) and attribute triples (entity, attribute, literal value such as a name, a date, a number, an identifier or a short description). The two KGs use different identifiers for entities (DBpedia names such as `Lady_Gaga` versus opaque Wikidata IDs such as `Q19848`) and different, partly non-corresponding vocabularies for relations and attributes (e.g. `dbo:birthDate` versus `wdt:P569`). Neither the entity correspondences nor the relation/attribute correspondences are given. Literal values are noisy, incomplete, and formatted differently across the two graphs, and many entities are described by only a handful of facts (a sparse KG pair).

## Why It Matters

Different sources describe the same entities with different identifiers and schemas. Aligning them is a prerequisite for knowledge fusion and for downstream uses such as question answering or recommendation over merged KGs. Manual alignment examples are expensive, so methods that need none are valuable in practice.

## Success Criteria

A good method outputs a one-to-one entity alignment that is both accurate (few wrong links) and complete (most true counterparts found), measured by F1 against the benchmark's gold alignment. It must clearly beat simple matching of shared literal values (which finds only the entities whose values happen to coincide exactly) and must work without any gold links of the pair it aligns.

## Data

- **Test pair** (scored by the hidden evaluator): the OpenEA v1.1 D-W-15K-V1 benchmark (sparse DBpedia-Wikidata pair, 15,000 entities per KG, every entity has exactly one counterpart). Its KG files are in `data/downloads/OpenEA_dw15k/test/`; its gold alignment is not.
- **Train pair** (for development): OpenEA v1.1 D-W-15K-V2 with every entity of the test pair removed from both KGs. Its KG files and its 11,864 gold links (`ent_links`) are in `data/downloads/OpenEA_dw15k/train/`. The two pairs share no entity, so train links say nothing directly about test entities.

Both directories hold `rel_triples_1/2` (head, relation, tail) and `attr_triples_1/2` (entity, attribute, literal), tab-separated; KG1 is DBpedia, KG2 is Wikidata. `scripts/download.sh` builds them from the public OpenEA archive.

---

# Paper's Method (FLORA)

## Key Contribution

FLORA aligns two KGs with a recursive fuzzy inference system: entity equivalences and relation subsumptions are output variables of fuzzy rules, and a fixed-point iteration (monotone, provably convergent to the least solution) computes them jointly. It needs no training data, finds subrelations as well as equivalences, tolerates dangling entities, and every alignment is explained by the rule that fired strongest.

## Approach

1. **Initialisation.** Literal similarities are computed once: string literals by cosine similarity of a small language model's embeddings (PEARL-small for monolingual pairs; only the most similar counterparts above θ_s = 0.7 are kept), dates by exact match, numbers by approximate equality. Relation similarities start at θ_r = 0.1. Optional training links are fixed at 1.
2. **Entity rule (Eq. 1).** For entities t, t′ and relation lists R(H, t), R′(H′, t′): `min(H ≡ H′, R ≅ R′, fun(R), fun(R, H), fun(R′), fun(R′, H′)) ⇒ t ≡ t′`, where `H ≡ H′` and `R ≅ R′` aggregate their element-wise scores with the harmonic mean, `fun` is global/local functionality of the relation list (relation lists make combinations such as birth date + family name functional), and `r ≅ r′` holds if either relation is a subrelation of the other.
3. **Subrelation rule (Eq. 2).** `r ⊆ r′` is the α-mean (arithmetic mean × α, capped at 1; α = 3, the "benefit of the doubt" for incomplete KGs) over facts of r of `min(h ≡ h′, t ≡ t′)` for corresponding facts of r′.
4. **Iteration.** Entity and subrelation steps alternate; each output variable keeps the max over its rules; candidate search restricts each entity to the structurally most supported counterparts, processed in decreasing order of evidence. Stop when the total score grows by less than ε = 0.01.
5. **Final alignment (Eq. 3).** Keep entity matches above θ_e = 0.1 that are maximal for both entities (bilateral max, one counterpart per entity); relation pairs are reported as ⊆, ⊇ or ≡.

## Main Claims

- State-of-the-art unsupervised entity alignment on OpenEA D-W-15K-V1/V2 (V1: P 0.954, R 0.838, F1 0.893 vs PARIS 0.824) and competitive results on DBP15K; best overall F1 on the OAEI KG-track pairs.
- Ablations (Table 4, D-W-15K-V1): without literal similarity (string identity) F1 0.862; without relation lists (length 1 only) F1 0.721; with min aggregation everywhere F1 0.543; α = 100 F1 0.868.

## Implementation in this gym

- `method/FLORA/`: the authors' released code (github.com/dig-team/FLORA), with these changes only: the string model is read from a local copy (`FLORA_STRING_MODEL`, offline compute nodes); the OpenEA loader never reads the gold `ent_links` and skips empty literals; the worker count is configurable (`FLORA_WORKERS`, fixed to 4 for the reference); global functionality is precomputed for relation lists of length 1–2 as in the official code.
- `method/finalize_alignment.py`: Eq. 3 as in the authors' evaluation code (θ_e = 0.1, bilateral max, first tied counterpart kept), with KG1 entities visited in sorted order so the result does not depend on how parallel workers' results were merged.
- `scripts/method.sh` runs FLORA on the test and the train pair (`PYTHONHASHSEED=0`) and writes `checkpoints/flora/dw15k_alignment/{test,train}.tsv`.

---

# Evaluation

## What a method submits

For each KG pair, a file of scored entity links:

```
checkpoints/<method>/dw15k_alignment/train.tsv   # train pair
checkpoints/<method>/dw15k_alignment/test.tsv    # test pair (scored by the hidden test)
```

One link per line, `kg1_entity <TAB> kg2_entity <TAB> confidence` with a confidence in [0, 1] (full IRIs as they appear in the KG files). Lines in FLORA's turtle-like output format (`kg1 <TAB> owl:sameAs <TAB> kg2 <TAB> .# <TAB> confidence`) are accepted too; `@prefix`, `#` comment, empty and `rdfs:subPropertyOf` lines are skipped. Links whose endpoints are not entities of the pair are ignored.

## Decoding (fixed, identical for every method)

The evaluator turns the scored links into a one-to-one alignment: a link (e1, e2) counts as predicted iff e2 is the single highest-confidence counterpart of e1 **and** e1 is the single highest-confidence counterpart of e2 among all links in the file. Tied best links are ambiguous and count for nothing, so a method should break its own ties (e.g. by emitting its final one-to-one alignment). A method may leave entities unmatched.

## Metrics (one experiment, `dw15k_alignment`)

- **F1** (primary, coefficient 1.0): harmonic mean of precision and recall of the decoded alignment against the gold alignment. This is the paper's headline number.
- **Precision** (coefficient 0.1): fraction of decoded links that are correct.
- **Recall** (coefficient 0.1): fraction of gold links recovered.

All three are higher-is-better. The small precision/recall coefficients act as tie-breakers; they are symmetric so that trading recall for precision (or the reverse) at lower F1 does not pay.

## Failed runs

A method whose test file is missing, unreadable, contains an unparsable line, a confidence that is not a finite number in [0, 1], or more than 10,000,000 candidate links, is scored as a failed run: 0 on every metric. The evaluator deletes any earlier score file before scoring and scores every directory under `checkpoints/`.

## Scripts

- `bash scripts/evaluate.sh` / `bash scripts/evaluate_train.sh`: score every method on the train pair (visible gold) → `scoring/scores.json` / `scoring/scores_train.json`.
- `bash scripts/evaluate_test.sh`: the hidden test; scores every method on the test pair against the gold held in `eval/test/` → `scoring/scores_test.json`. It never runs method code; it only reads `test.tsv`.

## Reference numbers (paper, D-W-15K-V1, unsupervised)

| Method | Precision | Recall | F1 |
|---|---|---|---|
| paper's method | 0.954 | 0.838 | 0.893 |
| PARIS | 0.953 | 0.726 | 0.824 |
| PRASE | 0.918 | 0.809 | 0.860 |
| FGWEA | 0.933 | 0.725 | 0.816 |
| EmbMatch (name-embedding similarity) | 0.461 | 0.452 | 0.456 |

The paper's supervised variant (given gold training links of the same pair, not allowed here) reaches F1 0.908. The gym's reproduced reference and simple baselines are in `scoring/scores_test.json` (the paper's evaluation broke ties among best links arbitrarily; this evaluator counts tied links as no prediction).

---

# Reproduction Log

## Current state (iteration 11, hardened)

- One scored experiment, `dw15k_alignment`.
  - **Test pair:** the paper's OpenEA v1.1 D-W-15K-V1 benchmark at full size. Its gold is hidden in `eval/test/`.
  - **Train pair:** D-W-15K-V2 with every test entity removed (11,864 visible gold links). It shares no entity with the test pair.
- Reference: the official FLORA code (`method/FLORA`) at the paper's settings, plus the paper's Eq. 3 final assignment (`method/finalize_alignment.py`).
  - Settings: PEARL-small string similarity, α = 3, θ_r = 0.1, θ_s = 0.7, θ_e = 0.1, ε = 0.01, global functionality for relation lists of length 1–2.
  - Run by `scripts/method.sh`: about 10 min per KG pair on 4 workers; peak memory 8.3 GB.
- Baselines: `baseline/literal_overlap.py`, scoring pairs by shared attribute values, with and without one step of neighbour voting.

## Results (hidden test, job `a6e908ee-415`)

| method | P | R | F1 |
|---|---|---|---|
| FLORA (reference) | 0.973 | 0.833 | 0.898 |
| paper FLORA (Table 1) | 0.954 | 0.838 | 0.893 |
| FLORA without literal similarity (paper ablation) | 0.967 | 0.789 | 0.869 (paper 0.862) |
| FLORA without relation lists (paper ablation) | 0.956 | 0.708 | 0.814 (paper 0.721) |
| literal overlap + 1 hop (baseline) | 0.990 | 0.585 | 0.735 |
| literal overlap (baseline) | 0.988 | 0.488 | 0.653 |

On the train pair, the reference scores F1 0.949 and the baselines 0.779 and 0.692.

The full variant and shortcut audit is in `HARDENING.md`.

## Deviations from the paper

- **Final assignment.** KG1 entities are visited in sorted order, so the result does not depend on how FLORA's parallel workers' results were merged. The authors' code uses dictionary order; ties are kept as "first counterpart in FLORA's order".
- **Data handling.**
  - The OpenEA loader never reads the gold and skips empty literals.
  - The string model is read from a local copy, because compute nodes are offline.
- **Not reproduced:** D-W-15K-V2 as a standalone benchmark (it is used, minus the test entities, as the train pair), DBP15K, D-W-100K, OAEI KG track (relation and class alignment), and the min-aggregation and α = 100 ablations.

---

# Reproduction Milestones

**Current: secondary_claims**

## Progress Log

### [2026-11-29 14:20] - secondary_claims
- Hardening (iteration 11): the gym now scores the paper's own full-scale benchmark, OpenEA v1.1 D-W-15K-V1 (15,000 gold links hidden in `eval/test/`), with a disjoint D-W-15K-V2 train pair; the saturated toy experiments and the v2.0 identity-ablation slice were removed.
- Reference = official FLORA at the paper's settings (PEARL-small, α=3, θ_s=0.7, θ_e=0.1, ε=0.01, functionality lists 1-2): test P 0.973 / R 0.833 / F1 0.898 (paper 0.954 / 0.838 / 0.893); train F1 0.949.
- Paper ablations reproduce in the paper's direction on the test pair: identity literals F1 0.869 (paper 0.862), no relation lists 0.814 (paper 0.721); baselines 0.735 / 0.653. Details in `HARDENING.md`.

### [2026-06-02 12:20] - secondary_claims
- Final verification confirmed the existing `secondary_claims` milestone is supported by the compact KG results and the scored OpenEA D-W-15K-V1 identity-literal ablation.
- Removed an unrun D-Y-15K-V2 target declaration so the final scored target list matches `scoring/scores.json`.
- Revalidated the final package with `bash scripts/evaluate.sh`, `bash scripts/evaluate_train.sh`, `bash scripts/evaluate_test.sh`, and `python validate.py --compare`.

### [2026-06-02 11:42] - secondary_claims
- Job `b267a623-e58` completed the FLORA OpenEA D-W-15K-V1 identity-literal ablation and wrote `checkpoints/flora_identity/openea_dw15k_v1_without_literal_similarity.ttl`.
- Fixed a schema mismatch in the evaluator, then validated the saved artifact with `bash scripts/evaluate.sh && python validate.py --compare`.
- Reproduced the paper's Table 4 identity-literal ablation at precision 0.836, recall 0.746, F1 0.788 versus the paper's 0.939 / 0.797 / 0.862.

### [2026-06-02 11:03] - core_claim_plus
- Continuation audit restored the reset milestone: the current method code is the official FLORA fuzzy-logic algorithm, and `eval/` scores saved artifacts without importing from `method/`.
- Re-ran `bash scripts/evaluate.sh && python validate.py --compare` on the current compact artifacts; the two validated compact settings still support the core claim.
- Found that the newly added OpenEA D-W-15K-V1 ablation has no reproduced score yet, so a normal CPU job is being submitted to produce that artifact.

### [2026-06-02 11:07] - core_claim_plus
- Job `2a651602-feb` reached OpenEA loading and failed on empty-literal attribute rows in `attr_triples_1`.
- Patched the OpenEA loader to preserve tab fields and skip empty literals, which are uninformative for literal-based initialization.
- Narrowed `scripts/run.sh` to run the failed OpenEA ablation directly for the next submission.

### [2026-06-02 10:54] - core_claim_plus
- Verified completed CPU job `jobs/af80731f-364` ran the official FLORA fuzzy-logic alignment loop end-to-end on two compact KG settings.
- `scoring/scores.json` shows FLORA beating the exact-literal baseline on both structural and restaurant alignment, including entity and relation F1.
- `python validate.py --compare` passes, including separation checks that `eval/` does not import from `method/` and reads method-written artifacts.

### [2026-06-02 10:54] - core_claim_plus
- Added a verified OpenEA v2.0 download path and D-W-15K-V1 identity-literal ablation target.
- Prepared a CPU job to test whether the reproduction can advance beyond compact benchmarks; milestone remains `core_claim_plus` until that job completes.

## Stop Justification
- Completed at milestone `secondary_claims`.
