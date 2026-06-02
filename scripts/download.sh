#!/bin/bash
# Download all data and models needed for this environment.
#
# Run on a node with internet access BEFORE building the container
# or submitting compute jobs.
#
# This script should be idempotent — safe to run multiple times.
# It should skip files that already exist.
#
# Update the storage estimate below as you add downloads.
#
# Estimated total download size: 0.25 GB for OpenEA v2.0
# Estimated disk usage after extraction: about 1.1 GB for OpenEA v2.0
#
# This script is for future portability. Write downloads to workspace-local
# paths so a future user with just the workspace can run it and get every
# external artifact needed by the benchmark.

set -e

cd "$(dirname "$0")/.."

mkdir -p data/downloads

# The compact reproduction datasets and small embedding pickles are tracked
# under data/flora_synthetic. The OpenEA archive below is used for the
# D-W-15K-V1 identity-literal ablation experiment.
# Verified with ranged GET because the signed Figshare/S3 target rejects HEAD:
# curl -L --fail --range 0-0 https://ndownloader.figshare.com/files/34234391
mkdir -p data/downloads/OpenEA
if [ ! -f data/downloads/OpenEA/OpenEA_dataset_v2.0.zip ]; then
  curl -L --fail --retry 3 \
    -o data/downloads/OpenEA/OpenEA_dataset_v2.0.zip \
    https://ndownloader.figshare.com/files/34234391
fi

if [ ! -d data/downloads/OpenEA/OpenEA_dataset_v2.0 ]; then
  python - <<'PY'
from pathlib import Path
from zipfile import ZipFile

archive = Path("data/downloads/OpenEA/OpenEA_dataset_v2.0.zip")
target = Path("data/downloads/OpenEA")
with ZipFile(archive) as zf:
    zf.extractall(target)
PY
fi
