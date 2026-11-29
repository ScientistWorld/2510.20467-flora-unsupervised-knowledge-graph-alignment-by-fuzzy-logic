# Experiment Overview

## dw15k_alignment

Establishes how well a method aligns the entities of two independently built, sparse, real-world knowledge graphs (DBpedia and Wikidata) without being given any aligned examples of that pair. The hidden test pair is the standard OpenEA D-W-15K-V1 benchmark at full size (15,000 entities per graph, 15,000 gold links); a disjoint DBpedia-Wikidata pair with visible gold is provided for development.

The score is the F1 of the method's one-to-one entity alignment against the gold alignment, with precision and recall as small symmetric tie-breakers. Simple matching of shared attribute values already finds a large, very precise part of the alignment, so the experiment rewards methods that recover the many entities whose names and values do not coincide, without giving up precision. The paper's own numbers on this benchmark (F1 0.893 for its method, 0.824 for PARIS) and the gym's reproduced reference leave room above: about one in six gold links is still missed by the reference.
