#!/bin/bash
set -e

echo "Inicializando Autoridade Certificadora (CA)..."

mkdir -p $SECRETS_DIR/certs $SECRETS_DIR/newcerts
touch $SECRETS_DIR/index.txt
# Verifica se serial existe, senão cria
if [ ! -f "$SECRETS_DIR/serial" ]; then
    echo "1000" > $SECRETS_DIR/serial
fi

CA_KEY="/certs/ca.key"
CA_CRT="/certs/ca.crt"

if [ ! -f "$CA_KEY" ]; then
    echo "Gerando chave privada da CA (ECC P-256)..."
    openssl ecparam -name prime256v1 -genkey -noout -out $CA_KEY
    
    echo "Criando certificado autoassinado da CA raiz..."
    openssl req -new -x509 -config /ca/openssl.cnf -key $CA_KEY -out $CA_CRT -days 3650 \
        -subj "/O=SecureLink Ltda./CN=SecureLink Root CA"
    echo "CA raiz inicializada."
else
    echo "Chave CA ja existe. Pulando criacao da CA raiz."
fi

# Emitindo certificados
/ca/scripts/issue_cert.sh server server_cert
/ca/scripts/issue_cert.sh cliente_norte client_cert
/ca/scripts/issue_cert.sh cliente_sul client_cert

echo "Processo de CA finalizado com sucesso."
