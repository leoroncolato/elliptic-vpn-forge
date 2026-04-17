#!/bin/bash
set -e

CLIENT_ID=${CLIENT_NAME:-"cliente_norte"}
echo "Iniciando OpenVPN Client ($CLIENT_ID)..."

mkdir -p /dev/net
if [ ! -c /dev/net/tun ]; then
    mknod /dev/net/tun c 10 200
fi

while [ ! -f "/certs/$CLIENT_ID.crt" ]; do
    echo "Aguardando certificados ($CLIENT_ID)..."
    sleep 2
done

# Aguardando CA root
while [ ! -f /certs/ca.crt ]; do
    echo "Aguardando CA..."
    sleep 2
done

exec openvpn --config /etc/openvpn/client.conf --cert /certs/${CLIENT_ID}.crt --key /certs/${CLIENT_ID}.key
