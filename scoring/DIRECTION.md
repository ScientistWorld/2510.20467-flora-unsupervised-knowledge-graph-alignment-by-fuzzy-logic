# Research Direction

## Research Problem

Unsupervised entity alignment between two real-world KGs whose identifiers, schemas and literal formats differ, on a sparse pair where many entities have few facts and no exactly matching name or value.

## Core Contribution of the Paper

Joint, interpretable reasoning over entities and relations: alignment scores of entities and of relations reinforce each other through rules that exploit (combinations of) functional relations and literal similarity, iterated to a provable fixed point, with no training data.

## Approach Scope

In scope: better literal/name similarity, better structural propagation or rule design, better use of relation/attribute correspondences, better candidate search or final assignment, self-training from the method's own confident links, transfer of knowledge learned on the train pair (e.g. schema correspondences), or entirely different unsupervised alignment methods — as long as no gold link of the test pair is used.

Where the reference falls short: it misses about one in six gold links on the test pair (recall ≈ 0.83 at precision ≈ 0.97), mostly entities with few facts and no closely matching literal; the paper's supervised variant shows that more anchors raise recall.

## Out of Bounds

Using gold or published alignments of the test pair from any source (including re-downloading the public benchmark), web lookup of entities, hand-made dictionaries tailored to these KGs, or editing the evaluator or other methods' outputs.
