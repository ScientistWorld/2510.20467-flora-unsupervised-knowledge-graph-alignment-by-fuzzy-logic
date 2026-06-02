# Reproduction Milestones

**Current: core_claim**

## Progress Log

### [2026-06-02 10:45] - core_claim
- Audited the continuing workspace and confirmed `method/FLORA` implements the paper's fuzzy-logic iterative entity/relation alignment rather than a surrogate.
- Added paper-reported OpenEA and OAEI headline results to `scoring/reference.json` while retaining compact scored benchmarks.
- Revalidated `scripts/evaluate.sh` and `python validate.py --compare` locally after the scoring fixes.

### [2026-06-02 10:42] - core_claim
- Ran the official FLORA fuzzy-logic alignment implementation on two compact KG alignment benchmarks.
- Verified FLORA recovers the structural benchmark entity and relation alignments with F1 1.0, while the literal baseline fails relation recovery.
- Evaluation is method-agnostic and reads scored alignment artifacts from `checkpoints/<method>/`.

## Stop Justification
