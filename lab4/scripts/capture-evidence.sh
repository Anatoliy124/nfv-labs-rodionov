#!/bin/bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
LAB4_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

stages=(
  01-topology
  02-controller-and-baseline
  03-proactive-flow
  04-acl-active
  05-acl-removed
  06-controller-down-secure
  07-controller-down-standalone
  08-controller-restored
  09-direct-delete-flow
  10-flow-restored-via-odl
  11-final-artifact
)

for stage in "${stages[@]}"; do
  gnome-terminal --wait --full-screen --title="Ubuntu Terminal - ЛР4" \
    --working-directory="$LAB4_DIR" -- \
    python3 "$SCRIPT_DIR/capture-terminal-screenshot.py" \
      "evidence/${stage}.txt" "evidence/${stage}.png"
done
