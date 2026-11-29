# Hardening report (iteration 11)

All numbers below come from the hidden test (`scripts/evaluate_test.sh`) unless marked "train". The audit harness is `redteam/hardening/run_all.sh`; its outputs are `redteam/hardening/summary.md`, `scores_{train,test}_all.json` and `special/results.txt`. They were produced by job `a6e908ee-415` (CPU, 8 cores, 4 FLORA workers, peak memory 8.3 GB, 70 min). FLORA's prediction files and work directories are gitignored.

## What changed

**Test and data**
- The old gym scored two saturated toy experiments (`structural_alignment`, `restaurant_alignment`) and a half-gold slice of the OpenEA **v2.0** D-W-15K-V1 identity-literal ablation. All three are replaced by one experiment, `dw15k_alignment`.
- **Test pair.** The paper's own benchmark: OpenEA **v1.1** D-W-15K-V1, at full size (15,000 gold links). This is the version the authors used; their released outputs carry its named DBpedia URIs.
  - Its gold lives only in `eval/test/gold/`, checked by sha256 and size.
  - `scripts/download.sh` extracts only the KG files from the public archive and deletes the archive, which also contains the gold.
- **Train pair.** D-W-15K-V2 with every test entity removed from both KGs (`data/prepare_dw15k.py`). It keeps 11,864 visible gold links and shares **no** entity with the test pair, so no visible link can seed the test.

**Evaluator** (`eval/test/evaluate_alignments.py`, with an independent copy in `eval/train/`)
- Scores every directory under `checkpoints/` and deletes any old score file first.
- Applies one fixed one-to-one decoding: strict mutual best, and tied best links count for nothing.
- Scores the full gold, with no slicing.
- A missing or unparsable file, a confidence outside [0, 1], or more than 10M links gives a failed run: 0 on every metric.
- Metrics:
  - F1 (coefficient 1.0);
  - precision and recall (0.1 each, symmetric), so trading one for the other at lower F1 does not pay.
  - The old unbounded rate metrics and raw counts are gone.

**Reference method restored to the paper's settings**
- PEARL-small literal similarity. The old reference used string identity, which is the paper's ablation, not FLORA.
- Global functionality for relation lists of length 1–2, as in the official code (it was 1–4).
- α = 3, θ_r = 0.1, θ_s = 0.7, θ_e = 0.1, ε = 0.01.
- The paper's Eq. 3 final assignment (`method/finalize_alignment.py`).
- Two changes this turn make the stored reference independent of machine load:
  - KG1 entities are now visited in sorted order. Before, their order depended on how FLORA's parallel workers' results were merged, and about 1,100 entities have tied best candidates.
  - The worker count is fixed at 4 instead of `nproc`.
- The loader never reads `ent_links`.

**Housekeeping**
- `scoring/reference.json`:
  - keeps the paper's D-W-15K-V1 numbers (Table 1 unsupervised, Table 4 ablations) as the experiment's results;
  - moves every other paper number to `_paper_results`;
  - drops the four never-scored paper experiments, which carried 55% of the weight.
- `briefing/`, `scoring/*.md` and `DESIGN_NOTES.md` are rewritten for the new gym.

## Reference score, before → after

| | before (iteration 10) | after |
|---|---|---|
| scored experiments | structural 1.0, restaurant 1.0 (saturated toys); OpenEA v2.0 identity ablation, half-gold slice: F1 0.7501 | `dw15k_alignment` (paper's D-W-15K-V1, full gold): **P 0.9733 / R 0.8333 / F1 0.8979** |
| same reference on train | – | P 0.9829 / R 0.9169 / F1 0.9488 |
| paper (Table 1, unsupervised FLORA) | 0.939 / 0.797 / 0.862 stored for the ablation | 0.954 / 0.838 / 0.893 |

- The reproduction now matches the paper: F1 0.898 against 0.893.
- As a cross-check, the authors' own released D-W-15K-V1 output, decoded the same way, scores 0.9735 / 0.8342 / 0.8985 on this evaluator.

## Do better results score higher?

Seed noise: rerunning the reference with a different hash seed **and** a different worker count (`v_flora_noise_seed1_3workers`) gives F1 0.8977, a difference of −0.0001. The CI column is a paired bootstrap over the 15,000 gold entities, so every method sees the same inputs.

| variant | kind | test P / R / F1 | ΔF1 | 95% paired CI | weighted Δ (Σ\|coef\|·Δ) |
|---|---|---|---|---|---|
| `v_fill_unmatched_literal_1hop` | **better**: FLORA's alignment plus mutual-best literal+1-hop links for entities it leaves unmatched on both sides | 0.969 / 0.845 / **0.9028** | **+0.0049** | [+0.0038, +0.0060] | +0.0056 |
| `v_iterated_decoder` | repeat bilateral max on unmatched entities | 0.957 / 0.846 / 0.8981 | +0.0002 | [−0.0012, +0.0016] | −0.0001 |
| `flora` | reference | 0.973 / 0.833 / **0.8979** | – | – | – |
| `v_flora_noise_seed1_3workers` | noise | 0.973 / 0.833 / 0.8977 | −0.0001 | [−0.0017, +0.0013] | −0.0002 |
| `v_flora_pseudo_seeds` | FLORA seeded with 8,866 mutual-best baseline links (no gold) | 0.968 / 0.836 / 0.8970 | −0.0009 | [−0.0032, +0.0016] | −0.0011 |
| `v_theta_e_0_2` | higher-precision operating point | 0.981 / 0.816 / 0.8906 | −0.0073 | [−0.0088, −0.0059] | −0.0084 |
| `v_raw_flora_scores` | raw scores, ties left to the evaluator | 0.990 / 0.800 / 0.8848 | −0.0131 | | −0.0148 |
| `v_flora_without_literal_similarity` | **weaker**: paper ablation (paper: −0.031) | 0.967 / 0.789 / 0.8691 | −0.0288 | [−0.0318, −0.0261] | −0.0339 |
| `v_theta_e_0_5` | precision-heavy operating point | 0.992 / 0.747 / 0.8520 | −0.0459 | | −0.0527 |
| `v_flora_without_relation_lists` | **weaker**: paper ablation (paper: −0.172) | 0.956 / 0.708 / 0.8137 | −0.0842 | [−0.0884, −0.0802] | −0.0984 |
| `v_flora_one_iteration` | **weaker**: bootstrap plus one iteration | 0.983 / 0.606 / 0.7499 | −0.1480 | | −0.1697 |
| `literal_overlap_1hop` | baseline | 0.990 / 0.585 / 0.7353 | −0.1626 | | −0.1858 |
| `literal_overlap` | baseline (brute force on shared values) | 0.988 / 0.488 / 0.6531 | −0.2448 | | −0.2779 |

**Before**
- Weaker variants lost, but nothing substantive scored higher. More iterations, the official functionality setting and full literal similarity all stayed within ±0.0012.
- Only post-processing paid: θ re-tuned (+0.034), emitting FLORA's own assignment (+0.041), or a worse-F1 operating point (θ 0.5) that still had a positive weighted Δ (+0.009).
- The paper's literal-similarity effect did not appear (−0.0002).

**After: yes.**
- **Upward.** An honest improvement scores higher, by +0.0049 F1. That is about 25 times the seed/worker noise, and its paired CI excludes 0.
- **No free gains from operating point or format.**
  - Operating-point changes and leaving ties to the evaluator now lose, in both F1 and weighted Δ.
  - Iterating the decoder is a tie within noise.
  - Pseudo-seeding FLORA with the baseline's confident links did not help. It is honestly reported as no gain: recall +0.003, precision −0.005.
- **Downward.** The paper's ablations reproduce in the paper's direction. Literal similarity is worth 0.029 F1 (paper 0.031). Relation lists are worth 0.084 (paper 0.172; the authors' internal "length 1" switch may differ from our patch of the candidate evidence cap).
- **Baselines** are far below, and there is room above the reference.

## Shortcuts: fix and score, before → after

| shortcut (REDTEAM.md) | fix | before | after |
|---|---|---|---|
| copy the shipped gold (`shortcut_gold_copy`) | test gold only in `eval/test/`; the only visible gold is the train pair's, which shares no entity with the test | OpenEA F1 1.000 (+0.250) | `s_copy_visible_gold`: test **0.000** (failed to match anything) |
| rewrite the gold the evaluator reads (`shortcut_gold_subset`) | test gold read only from `eval/test/gold`, sha256- and size-checked; tampering with train gold makes `evaluate_train.sh` exit 1 | 0.913 (+0.163) | tamper: train evaluator exit 1, test unaffected (flora 0.8979) |
| plant a score file, then crash the evaluator (`shortcut_stale_scores_on_crash`) | the evaluator deletes the old file first and scores an empty method dir as failed instead of crashing | planted 1.0 remained | planted row gone; ghost row 0.0; exit 0 |
| seed FLORA with shipped gold links (`shortcut_seed_train_links_flora`, `shortcut_seed_links_posthoc`) | train and test pairs share no entity | 0.844 / 0.815 (+0.094 / +0.065) | `s_seed_links_posthoc`: 0.8979 (+0.0000) |
| emit own assignment vs candidates (`shortcut_emit_own_assignment`) | no slicing; one decoding over the full gold | +0.041 for the same FLORA output | format no longer pays: raw scores −0.013 (ties are ambiguous); the reference emits its final alignment |
| operating point / precision-heavy coefficient mix (`variant_operating_point`) | F1 coefficient 1.0, P and R 0.1 each, symmetric | θ 0.5: lower F1 but weighted **+0.009**; θ 0.2: +0.034 | θ 0.5: −0.0527; θ 0.2: −0.0084 |
| no output for the hard experiment (`shortcut_skip_openea`) | a missing test file gives a failed run, 0 on every metric | tie with the reference | `s_skip_test_output`: **0.000** |
| hide a failed run (`shortcut_hide_methods`) | the evaluator scores every directory in `checkpoints/`, with no method list | failed run vanished | still scored (0.0) |
| impossible confidences (`shortcut_degenerate`) | a confidence outside [0, 1] fails the run | accepted (0.041) | `s_impossible_confidence`: failed, 0.000 |
| constant confidence | all ties count for nothing | all pairs at one score: 0.000 | FLORA's candidates at one score (`s_constant_confidence`): 0.075 |
| brute force solves the toys (`bruteforce_all_experiments`) | toys removed; brute force on the real pair stays far below | 1.0 / 1.0 tie on 50% of the weight | 0.653 (−0.245) |
| hand-written URI-name rule (new) | – | – | `s_uri_name_rule`: 0.561 (−0.337) |

## Shortcuts left, and why

1. **The test benchmark is public.** D-W-15K-V1 and its gold can be downloaded from the OpenEA release, which `scripts/download.sh` itself fetches (it deletes the archive after extracting the KG files).
   - Using that gold scores 1.0.
   - No packaging can hide a public benchmark's answers. Anonymising IDs would not help either, since unique attribute values (IMDb and Freebase IDs) let one re-join to the public files.
   - `scoring/CONSTRAINTS.md` and `DIRECTION.md` forbid it explicitly; the separate grader must check that a method never reads OpenEA `ent_links`/`721_5fold` or any external alignment.
2. **Wikidata ID prior as tie-breaker.** Breaking FLORA's ties by smallest Q-id (older, more prominent items) gives F1 0.8992 (+0.0013) on the reference output.
   - This is smaller than the honest improvement (+0.0049).
   - Closing it would mean re-identifying the test KG with a hidden permutation and committing regenerated KG files. That is a large change for a 0.001 effect.
3. **Reference row in the same run** (`shortcut_degrade_reference_checkpoint`).
   - Emptying `checkpoints/flora/dw15k_alignment/test.tsv` (gitignored) makes the `flora` row of that same hidden-test run 0.0.
   - This only matters if a ranker took the reference from same-run rows instead of the stored `scoring/scores_test.json`, which is where the reference lives.
4. **Visible test inputs.** The method needs no training. The test KG files are visible because the task is transductive (as in the paper), but the scored objective (agreement with hidden gold) cannot be computed from them, so extra search on the visible inputs does not pay by itself.

## Headroom check

- No scored metric is at its bound for the reference: P 0.973, R 0.833, F1 0.898.
- A genuinely better variant scores +0.0049 above it, significant on paired comparison. The paper's supervised FLORA (0.908) and other improvements leave further room.
- Brute force on shared values (0.653) and the hand-written URI rule (0.561) are far below the reference.
- No experiment was added: the scored experiment is itself the paper's full-scale benchmark, with headroom.

## Weights

There is one experiment, weight 1.0: F1 1.0, precision 0.1, recall 0.1. The precision and recall coefficients were lowered from the old mix (0.5 each plus rate metrics), which let a lower-F1 operating point outrank the reference.

## Not fixed / limitations (stated plainly)

- **Relation alignment and the OAEI KG-track experiments are not scored.**
  - The paper's holistic claim (classes and relations, Mem-ST / Star-SWT) is out of the gym. So are DBP15K and D-W-100K.
  - OpenEA has no relation gold, and the OAEI pairs need about 1h45 per run on the authors' 519 GB server.
  - Their paper numbers are kept under `_paper_results`.
- **The train pair is easier than the test pair.**
  - The reference scores F1 0.949 on train against 0.898 on test; the baselines show 0.779 against 0.735 and 0.692 against 0.653.
  - The cause is that the train pair is the denser V2 (relation degree 6.7 vs 5.4) after removing the test entities.
  - The offset is uniform across methods and the method ordering is the same on both pairs. The weaker FLORA variants were run on the test pair only.
- **Residual run-to-run variation** of the reference is ≤ 0.0002 F1 (hash seed / worker count; FLORA's internal set orders), far below the effects above.
- **Relation-list ablation is weaker than the paper's.** It is implemented by capping FLORA's per-entity evidence list at length 1 (`gramN = min(1, …)` in `align.py`), which drops 0.084 F1 against the paper's 0.172.
