# SecureLink VPN - Ambiente Isolado

Este projeto implementa uma Infraestrutura de Chave Pública (PKI), além da topologia completa da rede contendo um Servidor VPN OpenVPN, e 2 clientes (Filial Norte e Sul). Toda a malha utiliza Criptografia via Curvas Elípticas (P-256) com cifra `CHACHA20-POLY1305` no data-channel.
Por cima do túnel rodamos uma transação segura entre os nós clientes autenticada através do Python `cryptography` via ECDH, ChaCha20-Poly1305 e HKDF-SHA256 como KDF derivador de chaves.

## Requisitos
- Docker (versão > 20.x)
- Docker Compose (versão > 2.x)

## Inicialização do Ambiente
Para construir, inicializar certificados e acoplar a topologia completa, basta um único comando. Na raiz do projeto, execute:
```bash
docker compose up --build
```
> O Docker instanciará a Autoridade Certificadora primeiro que, em frações de segundos, emitirá os CSRs baseado no IP/nome e colocará no diretório `/certs` junto com a chave privada OpenVPN P-256. Logo em seguida o Servidor é levantado e os clientes estabelecem Handshake.
> **NOTA sobre as transações Python**: A conexão é feita na lógica "one-shot" de forma automática (Transação única).

## Verificação e Exportação dos Logs para o Professor
Basta observar os logs do console de onde o docker compose foi gerado, em especial as marcações do arquivo python: `app_norte-1` (Servidor) e `app_sul-1` (Cliente) para ver o segredo compartilhado derivado entre o Norte e o Sul que fluíram perfeitamente sobre a Interface VPN `tun0`.

Para gerar o arquivo de Log como evidência que o professor solicitou da entrega e do teste bem estruturado:
```bash
docker compose logs app_norte app_sul openvpn_server > log_execucao_professor.txt
```
> Envie o arquivo gerado `log_execucao_professor.txt` como a evidência direta de funcionamento do script sem alteração da tela.

## Limpar o Ambiente
Para derrubar e deletar todos os certificados da CA para um próximo reinício seguro:
```bash
docker compose down -v
# Também pode limpar manualmente a pasta certs gerada
# rm -rf certs/*
```
