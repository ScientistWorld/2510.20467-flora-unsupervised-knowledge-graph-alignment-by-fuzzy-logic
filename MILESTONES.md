# Reproduction Milestones

**Current: core_claim**

## Progress Log

### [2026-06-02 10:50] - core_claim
- Reviewed CPU test job `jobs/af80731f-364`; it completed with exit code 0 in the packaged container.
- `scripts/run.sh` reran the baseline, FLORA method, evaluator, and `python validate.py --compare`.
- The fixed evaluator reports FLORA entity F1 1.0 and relation F1 1.0 on both compact benchmarks, while the exact-literal baseline fails relation recovery.

### [2026-06-02 10:45] - core_claim
- Audited the continuing workspace and confirmed `method/FLORA` implements the paper's fuzzy-logic iterative entity/relation alignment rather than a surrogate.
- Added paper-reported OpenEA and OAEI headline results to `scoring/reference.json` while retaining compact scored benchmarks.
- Revalidated `scripts/evaluate.sh` and `python validate.py --compare` locally after the scoring fixes.

### [2026-06-02 10:42] - core_claim
- Ran the official FLORA fuzzy-logic alignment implementation on two compact KG alignment benchmarks.
- Verified FLORA recovers the structural benchmark entity and relation alignments with F1 1.0, while the literal baseline fails relation recovery.
- Evaluation is method-agnostic and reads scored alignment artifacts from `checkpoints/<method>/`.

## Stop Justification

Reached `core_claim`: the official FLORA fuzzy-logic alignment implementation runs end-to-end in the packaged environment on two tracked KG alignment benchmarks, and the method-independent evaluator shows the proposed method outperforming a literal baseline while preserving relation-alignment constraints. Further progress would require scaling to full OpenEA/OAEI datasets, which is useful but not required for the minimum reusable gym.
