# Experiment Overview

## structural_alignment

This experiment tests whether a KG alignment system can recover correct cross-graph entity and relation matches in a compact setting where corresponding entities and predicates use different surface names. The purpose is to measure whether the system uses relational evidence rather than relying only on exact identifiers.

## restaurant_alignment

This experiment tests whether a KG alignment system works on the official small restaurant KG pair included with the source release and emits reusable alignment artifacts for both entities and relations. It functions as a lightweight compatibility and artifact-format benchmark.

## openea_dw15k_v1_without_literal_similarity

This experiment tests entity alignment on a standard OpenEA D-W-15K-V1 benchmark under a restricted lexical-evidence setting reported in the paper's ablation table. It measures whether a system can recover many gold entity links from the benchmark graph data when exact labels alone are insufficient.

## openea_dy15k_v2_without_literal_similarity

This experiment tests the same restricted lexical-evidence entity alignment setting on a second OpenEA benchmark pair. It checks whether performance transfers beyond the single D-W-15K-V1 graph pair.
