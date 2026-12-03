#!/usr/bin/env bash
set -euo pipefail

# Run inside dc1: docker exec -i clab-rodionov-l5-dc1 bash < configs/dc1.sh

supervisorctl start zebra mgmtd staticd bgpd >/dev/null 2>&1 || true
config interface startup Ethernet0
config interface startup Ethernet4
config interface ip add Ethernet0 10.53.100.1/24
config interface ip add Ethernet4 10.53.1.1/30

# The management default route has lower preference than the BGP-learned one.
if ip route show default dev eth0 | grep -q .; then
  ip route del default dev eth0
fi

vtysh -c 'configure terminal' \
  -c 'router bgp 65053' \
  -c 'bgp router-id 10.53.1.1' \
  -c 'no bgp ebgp-requires-policy' \
  -c 'neighbor 10.53.1.2 remote-as 65153' \
  -c 'address-family ipv4 unicast' \
  -c 'network 10.53.100.0/24' \
  -c 'exit-address-family' \
  -c 'end' \
  -c 'write memory'

echo 'dc1 interfaces and FRR BGP configuration applied'
