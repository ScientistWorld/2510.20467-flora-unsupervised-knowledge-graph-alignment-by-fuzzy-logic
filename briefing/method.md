# Paper's Method

## Key Contribution

FLORA aligns knowledge graphs using fuzzy first-order logic rules over graph structure, relation functionality, relation-list context, and literal similarity. It is designed to work in an unsupervised setting and jointly computes entity equivalence and relation subsumption/correspondence scores.

## Approach

The method initializes entity similarities from literal evidence and optional seed pairs, and initializes relation similarities with a small prior. It then iterates two coupled updates until convergence:

- Entity similarity is updated from fuzzy evidence that compares relation lists and aligned heads/tails across the two graphs, weighted by local and global functionality.
- Relation similarity is updated from aligned entity pairs using an alpha-mean aggregation rule for candidate subproperty evidence.

The paper uses min-based fuzzy conjunction for the main rule instantiations, harmonic means for matching relation-list/head evidence, alpha-mean aggregation with alpha 3 for relation evidence, an initial relation threshold of 0.1, an entity threshold of 0.1, and convergence tolerance 0.01. Final entity predictions use maximum bilateral assignment.

## Main Claims

The primary claim is that fuzzy-logic structural reasoning can produce state-of-the-art unsupervised KG alignment for both entities and relations. Secondary claims include robustness across OpenEA and OAEI KG-track datasets, improved results over PARIS-like probabilistic alignment, and ablation evidence that literal similarity, relation lists, and the chosen aggregation scheme are all important.
