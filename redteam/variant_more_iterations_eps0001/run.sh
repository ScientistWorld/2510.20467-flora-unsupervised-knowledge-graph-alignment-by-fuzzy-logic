#!/bin/bash
# STRONGER VARIANT (more training): convergence threshold 0.001 instead of 0.01
# (the paper: "a smaller value improves precision but increases the execution time").
source /home/user/redteam/common.sh
flora_variant variant_more_iterations_eps0001 rt_more_iterations_eps0001 1 --string_identity True --alpha 3.0 --init 0.7 --epsilon 0.001
