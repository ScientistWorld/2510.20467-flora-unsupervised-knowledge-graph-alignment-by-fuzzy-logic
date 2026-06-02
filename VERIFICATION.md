# Verification Report

## Initial Assessment
The workspace claimed milestone `secondary_claims`. That claim is justified: the official FLORA implementation is present under `method/`, existing artifacts include two compact KG alignment runs plus an OpenEA D-W-15K-V1 identity-literal ablation, and `python validate.py --compare` passes after the cleanup below.

The evaluation path is reusable for future methods: `eval/` reads prediction artifacts under `checkpoints/`, does not import from `method/`, and the train/test evaluators enumerate method keys rather than defaulting to one baked-in method.

## Issues Found
- Minor: `reference.json`, `TARGETS.md`, and `EXPERIMENTS.md` contained an unrun D-W-15K-V2 ablation target. This would have created a phantom target without a corresponding reproduced score.
- Minor: strict method-agnostic documentation in `briefing/evaluation.md` used the paper method name and literal-matching-specific phrasing where neutral system language was sufficient.
- Minor: reproduced-experiment weights did not give enough effective importance to the OpenEA ablation, which is the least saturated and most paper-like reproduced setting.
- Minor: the Figshare OpenEA download URL rejects `HEAD` after redirecting to a signed S3 target, but a ranged `GET` to the same URL returned `206 application/zip`; `scripts/download.sh` uses `curl -L --fail` GET and is portable.

## Fixes Applied
- Removed the unrun D-W-15K-V2 ablation target from the evaluator, method script, `reference.json`, `TARGETS.md`, and `EXPERIMENTS.md`.
- Rephrased `briefing/evaluation.md` to keep the problem/evaluation description method-agnostic.
- Reweighted the reproduced experiments so the OpenEA ablation carries the largest renormalized share among currently scored experiments.
- Re-ran `bash scripts/evaluate.sh`, `bash scripts/evaluate_train.sh`, `bash scripts/evaluate_test.sh`, and `python validate.py --compare`; all checks passed.

## Final Judgment
The workspace is ready to serve as a research gym. From-scratch agents can use the tracked data and method-independent evaluator without seeing the paper implementation, and improve-mode agents can compare against saved FLORA and baseline artifacts. The main limitation is scale: only the D-W-15K-V1 identity-literal ablation reaches a public paper dataset, while the other two reproduced settings are compact tracked KG checks.

- Milestone: secondary_claims
- Ready for gym use: yes
- Confidence: medium
- Key limitation: headline full literal-embedding and OAEI results are documented but not reproduced.
