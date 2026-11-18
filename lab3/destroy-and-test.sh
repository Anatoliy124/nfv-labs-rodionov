#!/bin/bash
set -e

DIR="$(cd "$(dirname "$0")" && pwd)"

export STUDENT=rodionov
export N=53

containerlab destroy -t "$DIR/lab3.clab.yml"
containerlab deploy -t "$DIR/lab3.clab.yml"

sleep 30

bash "$DIR/apply.sh"

sleep 10

echo "===== UNDERLAY BGP ====="
docker exec clab-rodionov-l3-leaf1 vtysh -c "show bgp ipv4 unicast summary"
docker exec clab-rodionov-l3-leaf2 vtysh -c "show bgp ipv4 unicast summary"

echo "===== EVPN BGP ====="
docker exec clab-rodionov-l3-leaf1 vtysh -c "show bgp l2vpn evpn summary"

echo "===== EVPN VNI ====="
docker exec clab-rodionov-l3-leaf1 vtysh -c "show evpn vni"

echo "===== HOST1 -> HOST2 ====="
docker exec clab-rodionov-l3-host1 ping -c 4 192.168.53.12

echo "===== HOST4 -> HOST3 ====="
docker exec clab-rodionov-l3-host4 ping -c 4 192.168.153.13

echo "===== ИЗОЛЯЦИЯ HOST1 -> HOST4 ====="
if docker exec clab-rodionov-l3-host1 ping -c 3 -W 2 192.168.153.14; then
    echo "ОШИБКА: между сегментами неожиданно появилась связность"
    exit 1
else
    echo "OK: изоляция сегментов подтверждена"
fi

echo "===== ПРОВЕРКА ЗАВЕРШЕНА ====="
