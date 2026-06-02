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
# Estimated total download size: 0 GB for the scaled benchmark
# Estimated disk usage after extraction: 0 GB for the scaled benchmark
#
# This script is for future portability. Write downloads to workspace-local
# paths so a future user with just the workspace can run it and get every
# external artifact needed by the benchmark.

set -e

cd "$(dirname "$0")/.."

mkdir -p data/downloads

# The compact reproduction datasets and small embedding pickles are tracked
# under data/flora_synthetic, so no external download is required for the
# current scored benchmark. Keep this script idempotent for fresh clones.
