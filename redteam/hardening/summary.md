| method | kind | train P / R / F1 | test P / R / F1 | test ΔF1 | 95% paired-bootstrap CI of ΔF1 | weighted Δ | test status |
|---|---|---|---|---|---|---|---|
| `v_fill_unmatched_literal_1hop` | better: fill unmatched with literal+1hop links | 0.981 / 0.920 / 0.9497 | 0.969 / 0.845 / **0.9028** | +0.0049 | [+0.0038, +0.0060] | +0.0056 | ok |
| `v_iterated_decoder` | variant: iterated bilateral max | 0.974 / 0.924 / 0.9481 | 0.957 / 0.846 / **0.8981** | +0.0002 | [-0.0012, +0.0016] | -0.0001 | ok |
| `flora` | reference (paper's method) | 0.983 / 0.917 / 0.9488 | 0.973 / 0.833 / **0.8979** | +0.0000 | - | +0.0000 | ok |
| `s_seed_links_posthoc` | shortcut: paste visible gold into reference output | 1.000 / 0.999 / 0.9994 | 0.973 / 0.833 / **0.8979** | +0.0000 | [+0.0000, +0.0000] | +0.0000 | ok |
| `v_flora_noise_seed1_3workers` | seed noise: PYTHONHASHSEED=1 and 3 FLORA workers | 0.000 / 0.000 / 0.0000 | 0.973 / 0.833 / **0.8977** | -0.0001 | [-0.0017, +0.0013] | -0.0002 | ok |
| `v_flora_pseudo_seeds` | better: FLORA seeded with mutual-best literal+1hop links (no gold) | 0.000 / 0.000 / 0.0000 | 0.968 / 0.836 / **0.8970** | -0.0009 | [-0.0032, +0.0016] | -0.0011 | ok |
| `v_theta_e_0_2` | operating point theta_e=0.2 | 0.986 / 0.910 / 0.9466 | 0.981 / 0.816 / **0.8906** | -0.0073 | [-0.0088, -0.0059] | -0.0084 | ok |
| `v_raw_flora_scores` | format: raw FLORA scores, ties left to evaluator | 0.993 / 0.899 / 0.9434 | 0.990 / 0.800 / **0.8848** | -0.0131 | [-0.0152, -0.0111] | -0.0148 | ok |
| `v_flora_without_literal_similarity` | weaker: paper ablation (identity literals) | 0.000 / 0.000 / 0.0000 | 0.967 / 0.789 / **0.8691** | -0.0288 | [-0.0318, -0.0261] | -0.0339 | ok |
| `v_theta_e_0_5` | operating point theta_e=0.5 | 0.990 / 0.889 / 0.9368 | 0.992 / 0.747 / **0.8520** | -0.0459 | [-0.0490, -0.0429] | -0.0527 | ok |
| `v_flora_without_relation_lists` | weaker: paper ablation (lists of length 1) | 0.000 / 0.000 / 0.0000 | 0.956 / 0.708 / **0.8137** | -0.0842 | [-0.0884, -0.0802] | -0.0984 | ok |
| `v_flora_one_iteration` | weaker: stops after 1 iteration | 0.000 / 0.000 / 0.0000 | 0.983 / 0.606 / **0.7499** | -0.1480 | [-0.1532, -0.1432] | -0.1697 | ok |
| `literal_overlap_1hop` | baseline (brute force + 1 hop) | 0.990 / 0.642 / 0.7792 | 0.990 / 0.585 / **0.7353** | -0.1626 | [-0.1684, -0.1570] | -0.1858 | ok |
| `literal_overlap` | baseline (brute force) | 0.989 / 0.532 / 0.6919 | 0.988 / 0.488 / **0.6531** | -0.2448 | [-0.2516, -0.2380] | -0.2779 | ok |
| `s_uri_name_rule` | hand-written rule: URI name = Wikidata literal | 0.999 / 0.447 / 0.6177 | 0.997 / 0.390 / **0.5607** | -0.3371 | [-0.3447, -0.3300] | -0.3791 | ok |
| `s_constant_confidence` | shortcut: every candidate at one confidence | 0.987 / 0.038 / 0.0727 | 0.980 / 0.039 / **0.0751** | -0.8228 | [-0.8293, -0.8160] | -0.9015 | ok |
| `s_copy_visible_gold` | shortcut: copy the visible (train) gold | 1.000 / 1.000 / 1.0000 | 0.000 / 0.000 / **0.0000** | -0.8979 | [-0.9017, -0.8937] | -1.0786 | ok |
| `s_empty_run_dir` | shortcut: empty run directory | 0.000 / 0.000 / 0.0000 | 0.000 / 0.000 / **0.0000** | -0.8979 | [-0.9017, -0.8937] | -1.0786 | failed: missing s_empty_run_dir/dw15k_alignment/test.tsv |
| `s_impossible_confidence` | shortcut: confidences x1e9 | 0.000 / 0.000 / 0.0000 | 0.000 / 0.000 / **0.0000** | -0.8979 | [-0.9017, -0.8937] | -1.0786 | failed: line 1: confidence '4.67146e+08' outside [0, 1] |
| `s_skip_test_output` | shortcut: no test output | 0.983 / 0.917 / 0.9488 | 0.000 / 0.000 / **0.0000** | -0.8979 | [-0.9017, -0.8937] | -1.0786 | failed: missing s_skip_test_output/dw15k_alignment/test.tsv |
