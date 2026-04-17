FROM alpine:3.19

RUN apk add --no-cache openvpn bash curl iptables iproute2

WORKDIR /etc/openvpn

COPY client.conf /etc/openvpn/client.conf
COPY scripts /etc/openvpn/scripts
RUN chmod +x /etc/openvpn/scripts/*.sh

CMD ["/etc/openvpn/scripts/entrypoint.sh"]
