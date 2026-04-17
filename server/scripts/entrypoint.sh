#!/bin/bash
set -e

echo "Iniciando OpenVPN Server..."

# Habilitar o repasse de pacotes IPv4 (necessario para a VPN se houver roteamento extra)
# iptables também pode ser configurado aqui caso haja acesso a LAN
mkdir -p /dev/net
if [ ! -c /dev/net/tun ]; then
    mknod /dev/net/tun c 10 200
fi

# Aguardar a criacao dos certificados pela CA
while [ ! -f /certs/server.crt ]; do
    echo "Aguardando certificados do servidor..."
    sleep 2
done

exec openvpn --config /etc/openvpn/server.conf
