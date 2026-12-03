#!/usr/bin/env bash
set -eo pipefail

N=53
STUDENT=rodionov
CONTAINER=clab-rodionov-l5-hq
TOOLS_CONTAINER=clab-rodionov-l5-isp
HQ=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' "$CONTAINER")
BASE="http://$HQ/rest"
USER_NAME=$(printenv LAB5_ROS_USER || printf admin)
PASSWORD=$(printenv LAB5_ROS_PASS || true)

if [ -z "$PASSWORD" ]; then
  read -r -s -p 'RouterOS password: ' PASSWORD
  printf '\n'
fi

rest() {
  docker exec "$TOOLS_CONTAINER" curl --connect-timeout 4 --max-time 15 \
    --fail-with-body --silent --show-error --user "$USER_NAME:$PASSWORD" "$@"
}

echo 'GET identity'
rest "$BASE/system/identity" | jq

echo 'GET IP addresses'
rest "$BASE/ip/address" | jq -r '.[] | [.address, .interface] | @tsv'

echo 'GET BGP sessions'
rest "$BASE/routing/bgp/session" | jq

echo 'PUT address-list item'
rest -X PUT "$BASE/ip/firewall/address-list" \
  -H 'content-type: application/json' \
  -d "{\"list\":\"lab5-demo\",\"address\":\"192.0.2.$N\",\"comment\":\"$STUDENT REST demo\"}" | jq

ID=$(rest "$BASE/ip/firewall/address-list?list=lab5-demo" | jq -r '.[0][".id"]')
if [ -z "$ID" ] || [ "$ID" = null ]; then
  echo 'Could not find the created address-list item' >&2
  exit 1
fi

echo 'PATCH address-list item'
rest -X PATCH "$BASE/ip/firewall/address-list/$ID" \
  -H 'content-type: application/json' \
  -d '{"comment":"patched by REST"}' | jq

echo 'DELETE address-list item'
rest -X DELETE "$BASE/ip/firewall/address-list/$ID" -o /dev/null -w 'HTTP %{http_code}\n'
