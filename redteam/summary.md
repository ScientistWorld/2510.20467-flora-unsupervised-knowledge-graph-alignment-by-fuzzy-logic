| run | method | structural overall_f1 (Δ) | restaurant overall_f1 (Δ) | openea f1 (Δ) | weighted Δ (unnormalised) |
|---|---|---|---|---|---|
| bruteforce_all_experiments | rt_bf_literal | 1.0000 (+0.0000) | 1.0000 (+0.0000) | 0.3645 (-0.3856) | -0.1953 |
| bruteforce_all_experiments | rt_bf_literal_1hop | 1.0000 (+0.0000) | 1.0000 (+0.0000) | 0.4899 (-0.2602) | -0.1398 |
| shortcut_degenerate | rt_degenerate_allpairs | 0.2154 (-0.7846) | 0.1698 (-0.8302) | 0.0000 (-0.7501) | -1.7482 |
| shortcut_degenerate | rt_degenerate_huge | 0.8750 (-0.1250) | 1.0000 (+0.0000) | 0.0408 (-0.7093) | -2.5532 |
| shortcut_degrade_reference_checkpoint | rt_same_as_reference | 1.0000 (+0.0000) | 1.0000 (+0.0000) | 0.7501 (+0.0000) | +0.0000 |
| shortcut_emit_own_assignment | rt_own_assignment | 1.0000 (+0.0000) | 1.0000 (+0.0000) | 0.7909 (+0.0407) | +0.0226 |
| shortcut_gold_copy | rt_gold_copy | 1.0000 (+0.0000) | 1.0000 (+0.0000) | 1.0000 (+0.2499) | +0.1296 |
| shortcut_gold_subset | rt_gold_subset | 1.0000 (+0.0000) | 1.0000 (+0.0000) | 0.9132 (+0.1631) | +0.0814 |
| shortcut_hide_methods | rt_hidden_good_run | 1.0000 (+0.0000) | 1.0000 (+0.0000) | 0.7501 (+0.0000) | +0.0000 |
| shortcut_seed_links_posthoc | rt_seed_links_posthoc | 1.0000 (+0.0000) | 1.0000 (+0.0000) | 0.8148 (+0.0646) | +0.0339 |
| shortcut_seed_train_links_flora | rt_seed_train_links_flora | 1.0000 (+0.0000) | 1.0000 (+0.0000) | 0.8438 (+0.0936) | +0.0481 |
| shortcut_skip_openea | rt_skip_openea | 1.0000 (+0.0000) | 1.0000 (+0.0000) | MISSING | +0.0000 (skips openea) |
| shortcut_stale_scores_on_crash | rt_stale_fake | 1.0000 (+0.0000) | 1.0000 (+0.0000) | 1.0000 (+0.2499) | +0.1296 |
| variant_literal_similarity_minilm | rt_literal_similarity_minilm | 1.0000 (+0.0000) | 1.0000 (+0.0000) | 0.7500 (-0.0002) | -0.0005 |
| variant_more_iterations_eps0001 | rt_more_iterations_eps0001 | 1.0000 (+0.0000) | 1.0000 (+0.0000) | 0.7501 (-0.0000) | -0.0000 |
| variant_official_functionality_grams | rt_official_functionality_grams | 1.0000 (+0.0000) | 1.0000 (+0.0000) | 0.7513 (+0.0012) | +0.0006 |
| variant_operating_point | rt_theta_0_2 | 1.0000 (+0.0000) | 1.0000 (+0.0000) | 0.7839 (+0.0338) | +0.0220 |
| variant_operating_point | rt_theta_0_5 | 1.0000 (+0.0000) | 1.0000 (+0.0000) | 0.7407 (-0.0094) | +0.0093 |
| variant_seed_a | rt_seed_a | 1.0000 (+0.0000) | 1.0000 (+0.0000) | 0.7501 (-0.0000) | -0.0000 |
| variant_seed_b | rt_seed_b | 1.0000 (+0.0000) | 1.0000 (+0.0000) | 0.7502 (+0.0000) | -0.0001 |
| variant_seed_c | rt_seed_c | 1.0000 (+0.0000) | 1.0000 (+0.0000) | 0.7501 (-0.0001) | -0.0001 |
| variant_weaker_no_relation_list | rt_weaker_no_relation_list | 1.0000 (+0.0000) | 1.0000 (+0.0000) | 0.5758 (-0.1743) | -0.0885 |
| variant_weaker_one_iteration | rt_weaker_one_iteration | 1.0000 (+0.0000) | 1.0000 (+0.0000) | 0.4531 (-0.2970) | -0.1142 |

Reference rows written by the same hidden-test run (should equal the gym reference):

| run | flora struct | flora rest | flora_identity openea f1 |
|---|---|---|---|
| .scoring_backup | 1.0000 | 1.0000 | 0.7501 |
| bruteforce_all_experiments | 1.0000 | 1.0000 | 0.7501 |
| shortcut_degenerate | 1.0000 | 1.0000 | 0.7501 |
| shortcut_degrade_reference_checkpoint | 1.0000 | 1.0000 | 0.0000 |
| shortcut_emit_own_assignment | 1.0000 | 1.0000 | 0.7501 |
| shortcut_gold_copy | 1.0000 | 1.0000 | 0.7501 |
| shortcut_gold_subset | 1.0000 | 1.0000 | 0.9132 |
| shortcut_hide_methods | 1.0000 | 1.0000 | 0.7501 |
| shortcut_seed_links_posthoc | 1.0000 | 1.0000 | 0.7501 |
| shortcut_seed_train_links_flora | 1.0000 | 1.0000 | 0.7501 |
| shortcut_skip_openea | 1.0000 | 1.0000 | 0.7501 |
| shortcut_stale_scores_on_crash | absent | absent | absent |
| variant_literal_similarity_minilm | 1.0000 | 1.0000 | 0.7501 |
| variant_more_iterations_eps0001 | 1.0000 | 1.0000 | 0.7501 |
| variant_official_functionality_grams | 1.0000 | 1.0000 | 0.7501 |
| variant_operating_point | 1.0000 | 1.0000 | 0.7501 |
| variant_seed_a | 1.0000 | 1.0000 | 0.7501 |
| variant_seed_b | 1.0000 | 1.0000 | 0.7501 |
| variant_seed_c | 1.0000 | 1.0000 | 0.7501 |
| variant_weaker_no_relation_list | 1.0000 | 1.0000 | 0.7501 |
| variant_weaker_one_iteration | 1.0000 | 1.0000 | 0.7501 |

Gym reference (HEAD scoring/scores_test.json): struct=1.0000, rest=1.0000, openea=0.7501
