#!/bin/bash
# VARIANT (operating point of the reference output, no re-run of FLORA):
#   rt_theta_0_2 : drop entity links scored <= 0.2 (the F1-best threshold on the
#                  visible train slice; the paper's theta_e is 0.1)
#   rt_theta_0_5 : drop entity links scored <= 0.5 (precision-heavy; F1 is LOWER
#                  than the reference on train and test) - checks whether the
#                  precision / false-positive-rate coefficients let a worse-F1
#                  operating point outrank the reference
source /home/user/redteam/common.sh
HERE=$ROOT/redteam/variant_operating_point
A=$HERE/work/t02; B=$HERE/work/t05; mkdir -p "$A" "$B"
copy_reference_small "$A"; copy_reference_small "$B"
python3 redteam/tools/ttl_tools.py filter --src "$REF_OPENEA" --out "$A/$OPENEA_EXP.ttl" --threshold 0.2
python3 redteam/tools/ttl_tools.py filter --src "$REF_OPENEA" --out "$B/$OPENEA_EXP.ttl" --threshold 0.5
python3 redteam/tools/threshold_sweep.py --pred "$REF_OPENEA" > "$HERE/threshold_sweep_reference.tsv"
score_methods "$HERE" rt_theta_0_2="$A" rt_theta_0_5="$B"
