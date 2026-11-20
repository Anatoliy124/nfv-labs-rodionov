#!/bin/bash
set -euo pipefail

STUDENT="${STUDENT:-rodionov}"
N="${N:-53}"
ODL="${ODL:-http://10.104.${N}.100:8181}"
FLOW_DIR="$(cd "$(dirname "$0")/../flows" && pwd)"
REST_CLIENT="${ODL_CURL_NODE:-clab-${STUDENT}-l4-h1}"

for file in "$FLOW_DIR"/s*.json; do
  [[ -e "$file" ]] || continue
  [[ "$(basename "$file")" == *acl-* ]] && continue
  filename="$(basename "$file" .json)"
  node="${filename%%-*}"
  case "$node" in
    s1) dpid=1 ;;
    s2) dpid=2 ;;
    *) echo "Skip unrecognized flow file: $file" >&2; continue ;;
  esac
  flow_id="${STUDENT}-${filename}"
  docker exec -i "$REST_CLIENT" curl --fail-with-body -sS -u admin:admin -X PUT \
    -H 'Content-Type: application/json' -H 'Accept: application/json' \
    --data-binary @- -o /dev/null \
    -w "PUT $flow_id: %{http_code}\n" \
    "$ODL/rests/data/opendaylight-inventory:nodes/node=openflow%3A${dpid}/flow-node-inventory:table=0/flow=$flow_id" < "$file"
done
