#!/bin/bash
# Hidden-test evaluator. No arguments: scores every method directory under
# checkpoints/ on the test KG pair against the hidden gold in eval/test/ and
# writes scoring/scores_test.json. It never runs or imports method code and
# never reads a number the method wrote about itself.
#   - the previous scoring/scores_test.json is deleted first;
#   - a method without a test output, or with an invalid one, is scored as a
#     failed run (0 on every metric);
#   - a non-zero exit means the evaluation itself failed: no score file exists.

set -euo pipefail

cd /home/user

mkdir -p scoring
rm -f scoring/scores_test.json

python eval/test/evaluate_alignments.py --predictions-root checkpoints --output scoring/scores_test.json
