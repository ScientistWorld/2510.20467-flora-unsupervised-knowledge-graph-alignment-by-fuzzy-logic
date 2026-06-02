# Problem Definition

## Research Question

The task is unsupervised alignment of two knowledge graphs: identify which entities in one graph denote the same real-world object as entities in the other graph, and identify which relations correspond across the two schemas. The setting assumes no manually provided alignment seed pairs for the main benchmark.

## Why It Matters

Knowledge graphs built by different sources often use different identifiers and relation names for the same facts. Reliable alignment lets downstream systems merge, compare, and reason over those graphs without manual curation.

## Success Criteria

A successful system produces high-quality entity and relation correspondences while remaining unsupervised. It should perform better than simple literal or name matching and should preserve relation/schema consistency, not just recover easy same-name entities.
