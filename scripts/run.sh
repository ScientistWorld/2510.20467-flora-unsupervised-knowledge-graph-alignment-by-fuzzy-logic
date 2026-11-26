#!/bin/bash
# TEMPORARY (redteam audit job): runs every redteam shortcut / variant and the
# hidden test for each. Restored to the gym's version with git after the audit.
set -e
cd /home/user
bash redteam/run_all.sh
