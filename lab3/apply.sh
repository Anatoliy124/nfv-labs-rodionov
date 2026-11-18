#!/bin/bash
set -e

DIR="$(cd "$(dirname "$0")" && pwd)"

bash "$DIR/configs/leaf1.sh"
bash "$DIR/configs/leaf2.sh"

docker exec -i clab-rodionov-l3-leaf1 vtysh < "$DIR/configs/leaf1-frr.conf"
docker exec -i clab-rodionov-l3-leaf2 vtysh < "$DIR/configs/leaf2-frr.conf"

docker exec clab-rodionov-l3-host3 ip link set eth1 up
docker exec clab-rodionov-l3-host3 ip addr replace 192.168.153.13/24 dev eth1

docker exec clab-rodionov-l3-host4 ip link set eth1 up
docker exec clab-rodionov-l3-host4 ip addr replace 192.168.153.14/24 dev eth1
