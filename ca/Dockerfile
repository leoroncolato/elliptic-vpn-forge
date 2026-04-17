FROM alpine:3.19

RUN apk add --no-cache openssl bash

WORKDIR /ca

COPY openssl.cnf /ca/openssl.cnf
COPY scripts /ca/scripts
RUN chmod +x /ca/scripts/*.sh

ENV CERTS_DIR=/certs
ENV SECRETS_DIR=/ca/secrets

CMD ["/ca/scripts/init_ca.sh"]
