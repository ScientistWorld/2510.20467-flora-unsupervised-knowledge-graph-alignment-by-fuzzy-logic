# Problem Definition

## Research Question

Unsupervised knowledge graph (KG) alignment: given two KGs built independently (here a DBpedia KG and a Wikidata KG), find which entity of one graph denotes the same real-world thing as which entity of the other graph, without being given any aligned example pairs for the graphs being aligned.

Each KG is a set of relation triples (head entity, relation, tail entity) and attribute triples (entity, attribute, literal value such as a name, a date, a number, an identifier or a short description). The two KGs use different identifiers for entities (DBpedia names such as `Lady_Gaga` versus opaque Wikidata IDs such as `Q19848`) and different, partly non-corresponding vocabularies for relations and attributes (e.g. `dbo:birthDate` versus `wdt:P569`). Neither the entity correspondences nor the relation/attribute correspondences are given. Literal values are noisy, incomplete, and formatted differently across the two graphs, and many entities are described by only a handful of facts (a sparse KG pair).

## Why It Matters

Different sources describe the same entities with different identifiers and schemas. Aligning them is a prerequisite for knowledge fusion and for downstream uses such as question answering or recommendation over merged KGs. Manual alignment examples are expensive, so methods that need none are valuable in practice.

## Success Criteria

A good method outputs a one-to-one entity alignment that is both accurate (few wrong links) and complete (most true counterparts found), measured by F1 against the benchmark's gold alignment. It must clearly beat simple matching of shared literal values (which finds only the entities whose values happen to coincide exactly) and must work without any gold links of the pair it aligns.

## Data

- **Test pair** (scored by the hidden evaluator): the OpenEA v1.1 D-W-15K-V1 benchmark (sparse DBpedia-Wikidata pair, 15,000 entities per KG, every entity has exactly one counterpart). Its KG files are in `data/downloads/OpenEA_dw15k/test/`; its gold alignment is not.
- **Train pair** (for development): OpenEA v1.1 D-W-15K-V2 with every entity of the test pair removed from both KGs. Its KG files and its 11,864 gold links (`ent_links`) are in `data/downloads/OpenEA_dw15k/train/`. The two pairs share no entity, so train links say nothing directly about test entities.

Both directories hold `rel_triples_1/2` (head, relation, tail) and `attr_triples_1/2` (entity, attribute, literal), tab-separated; KG1 is DBpedia, KG2 is Wikidata. `scripts/download.sh` builds them from the public OpenEA archive.
