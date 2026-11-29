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
