# Research Direction

## Research Problem

The benchmark focuses on unsupervised knowledge graph alignment: matching entities and relations across two KGs without manually supplied training alignments.

## Core Contribution

The paper's contribution is graph- and schema-aware alignment that jointly reasons about entities and relations. Future work should improve this family of unsupervised KG alignment methods rather than switching to supervised memorization or external lookup.

## Approach Scope

In-scope improvements include better unsupervised similarity initialization, improved structural propagation, relation-aware entity matching, entity-aware relation matching, or alternative fuzzy/probabilistic graph reasoning rules. Changes may alter the scoring or aggregation design as long as the method remains an unsupervised KG alignment system.

## Out of Bounds

Supervised training on the test gold alignments, manual dictionaries tailored to these KGs, web lookup of entity names, or methods that solve the task by using external labels rather than KG evidence are out of scope.
