#!/bin/bash
set -e

LEAF1=clab-rodionov-l3-leaf1

docker exec "$LEAF1" sudo supervisorctl start zebra mgmtd staticd bgpd >/dev/null

docker exec "$LEAF1" sudo config interface startup Ethernet0
docker exec "$LEAF1" sudo config interface startup Ethernet4
docker exec "$LEAF1" sudo config interface startup Ethernet8

docker exec "$LEAF1" sudo config interface ip add Ethernet4 10.53.0.0/31 || true
docker exec "$LEAF1" sudo config loopback add Loopback0 || true
docker exec "$LEAF1" sudo config interface ip add Loopback0 10.53.255.1/32 || true

docker exec "$LEAF1" sudo config vlan add 153 || true
docker exec "$LEAF1" sudo config vlan add 253 || true

docker exec "$LEAF1" sudo config vlan member add -u 153 Ethernet0 || true
docker exec "$LEAF1" sudo config vlan member add -u 253 Ethernet8 || true

docker exec "$LEAF1" sudo config vxlan add vtep 10.53.255.1 || true
docker exec "$LEAF1" sudo config vxlan evpn_nvo add nvo vtep || true
docker exec "$LEAF1" sudo config vxlan map add vtep 153 10153 || true
docker exec "$LEAF1" sudo config vxlan map add vtep 253 10253 || true

docker exec "$LEAF1" sudo config save -y
