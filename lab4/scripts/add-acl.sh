#!/bin/bash
set -euo pipefail

STUDENT="${STUDENT:-rodionov}"
N="${N:-53}"
ODL="${ODL:-http://10.104.${N}.100:8181}"
flow_id="${STUDENT}-acl-icmp-h3"
file="$(cd "$(dirname "$0")/../flows" && pwd)/acl-icmp-h3.json"
REST_CLIENT="${ODL_CURL_NODE:-clab-${STUDENT}-l4-h1}"

docker exec -i "$REST_CLIENT" curl --fail-with-body -sS -u admin:admin -X PUT \
  -H 'Content-Type: application/json' -H 'Accept: application/json' \
  --data-binary @- -o /dev/null \
  -w "PUT $flow_id: %{http_code}\n" \
  "$ODL/rests/data/opendaylight-inventory:nodes/node=openflow%3A1/flow-node-inventory:table=0/flow=$flow_id" < "$file"
