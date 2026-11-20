#!/bin/bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
COURSE_IMAGE_DIR="${COURSE_IMAGE_DIR:-$(cd "$SCRIPT_DIR/../../../labs/images" && pwd)}"

docker build --network=host -t ovs-lab:latest "$COURSE_IMAGE_DIR/ovs-lab"
docker build --network=host -t odl:chromium "$COURSE_IMAGE_DIR/odl"
