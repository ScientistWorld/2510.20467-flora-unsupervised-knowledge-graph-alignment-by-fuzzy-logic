# Experiment Overview

## structural_alignment

This experiment tests whether a KG alignment system can recover correct cross-graph entity and relation matches in a compact setting where corresponding entities and predicates use different surface names. The purpose is to measure whether the system uses relational evidence rather than relying only on exact identifiers.

## restaurant_alignment

This experiment tests whether a KG alignment system works on the official small restaurant KG pair included with the source release and emits reusable alignment artifacts for both entities and relations. It functions as a lightweight compatibility and artifact-format benchmark.

## openea_dw15k_v1_without_literal_similarity

This experiment tests entity alignment on a standard OpenEA D-W-15K-V1 benchmark under a reduced literal-initialization setting reported in the paper's ablation table. It measures whether a system can recover many gold entity links from the benchmark graph data without relying on embedding-based literal similarity.

## openea_dw15k_v2_without_literal_similarity

This experiment tests entity alignment on the denser OpenEA D-W-15K-V2 benchmark under the same reduced literal-initialization setting. It adds a second full benchmark slice so future systems are evaluated across more than one OpenEA graph density regime.
