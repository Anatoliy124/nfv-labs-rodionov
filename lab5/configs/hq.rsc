# 2026-12-03 18:04:33 by RouterOS 7.23.8
# system id = ckB+6BfvWAN
#
/interface ethernet set [ find default-name=ether1 ] disable-running-check=no
/interface ethernet set [ find default-name=ether2 ] disable-running-check=no
/interface ethernet set [ find default-name=ether3 ] disable-running-check=no
/interface wireguard add listen-port=13053 mtu=1420 name=wg-br
/routing bgp instance add as=65153 name=hq
/interface wireguard peers add allowed-address=10.53.254.2/32,10.53.200.0/24 endpoint-address=100.64.2.2 endpoint-port=13053 interface=wg-br name=peer1 persistent-keepalive=25s public-key="mERQ7caP9wdyJ+Ixjn6JVNRSNx8gD7qu+N95yxLFT0w="
/ip address add address=172.31.255.30/30 interface=ether1 network=172.31.255.28
/ip address add address=10.53.1.2/30 comment="to DC" interface=ether2 network=10.53.1.0
/ip address add address=100.64.1.2/30 comment=WAN interface=ether3 network=100.64.1.0
/ip address add address=10.53.254.1/30 interface=wg-br network=10.53.254.0
/ip dhcp-client add interface=ether1 name=client1
/ip firewall address-list add address=10.53.200.0/24 list=to-dc
/ip firewall filter add action=accept chain=input comment="input established" connection-state=established,related
/ip firewall filter add action=drop chain=input comment="input invalid" connection-state=invalid
/ip firewall filter add action=accept chain=input comment="containerlab management" in-interface=ether1
/ip firewall filter add action=accept chain=input comment="BGP from dc1" dst-port=179 in-interface=ether2 protocol=tcp src-address=10.53.1.1
/ip firewall filter add action=accept chain=input comment="allow ICMP" protocol=icmp
/ip firewall filter add action=accept chain=input comment="WireGuard from branch" dst-port=13053 in-interface=ether3 protocol=udp src-address=100.64.2.2
/ip firewall filter add action=drop chain=input comment="default deny input"
/ip firewall filter add action=accept chain=forward comment="forward established" connection-state=established,related
/ip firewall filter add action=drop chain=forward comment="forward invalid" connection-state=invalid
/ip firewall filter add action=accept chain=forward comment="DC to Internet" in-interface=ether2 out-interface=ether3
/ip firewall filter add action=accept chain=forward comment="branch to DC" in-interface=wg-br out-interface=ether2
/ip firewall filter add action=accept chain=forward comment="DC to branch" in-interface=ether2 out-interface=wg-br
/ip firewall filter add action=drop chain=forward comment="default deny forward"
/ip firewall nat add action=masquerade chain=srcnat comment="DC to Internet" out-interface=ether3
/ip route add comment=ISP dst-address=0.0.0.0/0 gateway=100.64.1.1
/ip route add dst-address=10.53.200.0/24 gateway=wg-br
/ip service set www disabled=yes
/routing bgp connection add instance=hq local.role=ebgp name=to-dc output.default-originate=if-installed .network=to-dc remote.address=10.53.1.1 .as=65053
/system identity set name=hq-rodionov
