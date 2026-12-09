#!/usr/bin/env bash
# Доступ к RESTCONF через management-интерфейс client1 на учебной машине.
set -eu
cd "$(dirname "$0")/.."
export STUDENT=rodionov N=53
port=${NFVO_LOCAL_PORT:-18653}
socat "TCP4-LISTEN:$port,bind=127.0.0.1,reuseaddr,fork" \
  EXEC:"docker exec -i clab-rodionov-l6-client1 nc 10.106.53.100 8181" &
relay=$!
trap 'kill "$relay" 2>/dev/null || true' EXIT
sleep 0.3
kill -0 "$relay"
NFVO_URL="http://127.0.0.1:$port" /usr/bin/python3 nfvo.py "$@" vnffg.yaml
