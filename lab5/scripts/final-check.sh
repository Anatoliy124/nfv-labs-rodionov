#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/../.."

printf 'ЛР5: Rodionov, ИСУ 409453, N=53\n'
date '+Время: %Y-%m-%d %H:%M:%S %Z'
printf '\nIdentity:\n'
grep -h '^/system identity set name=' lab5/configs/hq.rsc lab5/configs/br.rsc

printf '\neBGP:\n'
docker exec clab-rodionov-l5-dc1 vtysh -c 'show bgp summary' | tail -n 7

printf '\nBGP routes on dc1:\n'
docker exec clab-rodionov-l5-dc1 vtysh -c 'show ip route bgp' | tail -n 4

printf '\nBranch to DC:\n'
docker exec clab-rodionov-l5-pcb ping -c 2 -W 2 10.53.100.10 | tail -n 4

printf '\nDC to ISP HTTP:\n'
docker exec clab-rodionov-l5-srv1 curl -sS -o /dev/null -w 'HTTP %{http_code}\n' http://198.51.100.1/
docker logs --tail 2 clab-rodionov-l5-isp 2>&1 | tail -n 1
