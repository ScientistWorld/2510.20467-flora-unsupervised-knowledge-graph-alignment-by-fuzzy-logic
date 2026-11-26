#!/bin/bash
# CANDIDATE FIX: the gym changed the official code from precomputing global
# functionality for relation lists of length [1, 2] to [1..4] (method/FLORA/src/main.py,
# --functionalityGramN 4). This variant restores the official setting.
source /home/user/redteam/common.sh
flora_variant variant_official_functionality_grams rt_official_functionality_grams 1 "${REF_ARGS[@]}" --functionalityGramN 2
