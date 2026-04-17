#!/bin/bash
set -e

NAME=$1
EXT=$2

if [ -z "$NAME" ] || [ -z "$EXT" ]; then
    echo "Uso: $0 <nome> <extensao_x509>"
    exit 1
fi

KEY_FILE="/certs/${NAME}.key"
CSR_FILE="/certs/${NAME}.csr"
CRT_FILE="/certs/${NAME}.crt"

if [ ! -f "$CRT_FILE" ]; then
    echo "Gerando chaves para $NAME..."
    openssl ecparam -name prime256v1 -genkey -noout -out $KEY_FILE
    
    echo "Gerando CSR (Certificate Signing Request) para $NAME..."
    openssl req -new -key $KEY_FILE -out $CSR_FILE \
        -subj "/O=SecureLink Ltda./CN=${NAME}" -config /ca/openssl.cnf
        
    echo "Assinando o certificado $NAME..."
    openssl ca -batch -config /ca/openssl.cnf -extensions $EXT -days 365 \
        -notext -md sha256 -in $CSR_FILE -out $CRT_FILE
        
    echo "Certificado para $NAME emitido com sucesso."
else
    echo "Certificado $NAME ja existe."
fi
