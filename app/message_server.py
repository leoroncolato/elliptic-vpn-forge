import socket
import logging
import sys
import time

from crypto.ecdh import ECDH
from crypto.kdf import derive_key
from crypto.chacha20 import ChaCha20Cipher

logging.basicConfig(level=logging.INFO, format="%(asctime)s - SERVER - %(levelname)s - %(message)s")

def get_tun_ip():
    # Helper to get tun0 IP just for logging
    try:
        import os
        # ip addr show tun0 -> find line inet
        output = os.popen("ip -4 addr show tun0 2>/dev/null").read()
        for line in output.split("\\n"):
            if "inet " in line:
                return line.strip().split(" ")[1].split("/")[0]
        return ""
    except:
        return ""

def main():
    logging.info("Inicializando Aplicativo de Mensagens (Servidor)...")
    
    # Aguarda interface tun0 ficar ativa
    tun_ip = ""
    for i in range(30):
        tun_ip = get_tun_ip()
        if tun_ip:
            break
        logging.info("Aguardando interface VPN tun0...")
        time.sleep(2)
        
    if not tun_ip:
        logging.error("VPN tun0 nao ativou a tempo.")
        sys.exit(1)
        
    logging.info(f"Escutando na interface VPN IP: {tun_ip}")

    # Inicializar protocolo ECDH
    ecdh = ECDH()
    my_pub_key = ecdh.get_public_key_bytes()
    logging.info("Chave publica local (Servidor) gerada.")

    # Iniciar servidor TCP
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    # Escutar na rede da VPN (ou em todas, since as redes docker tambem estao aqui mas a comunicacao no log do cliente provara destino)
    server_socket.bind(('0.0.0.0', 5000))
    server_socket.listen(1)
    logging.info("Aguardando conexao do Cliente pela VPN na porta 5000...")
    
    conn, addr = server_socket.accept()
    logging.info(f"Conexao recebida de: {addr}")
    
    with conn:
        # FASE 1: Receber chave publica do cliente
        client_pub_key = conn.recv(1024)
        logging.info("Chave publica do Cliente recebida.")
        
        # FASE 2: Enviar chave publica do servidor
        conn.sendall(my_pub_key)
        logging.info("Chave publica do Servidor enviada ao cliente.")
        
        # Computar segredo
        shared_secret = ecdh.compute_shared_secret(client_pub_key)
        logging.info(f"Segredo Compartilhado derivado no Servidor: {shared_secret.hex()[:16]}...")
        
        # Derivar chave combinada (mesmo metadados do cliente)
        sym_key = derive_key(shared_secret, info=b"securelink-vpn-demo")
        logging.info(f"Chave Simetrica ChaCha20 gerada: {sym_key.hex()[:16]}...")
        
        cipher = ChaCha20Cipher(sym_key)
        
        # FASE 3: Receber payload cifrado
        # Esperado: 12 bytes nonce + tamanho dinâmico (ciphertext + tag)
        payload = conn.recv(4096)
        if payload:
            nonce = payload[:12]
            ciphertext = payload[12:]
            logging.info(f"Payload criptografado recebido. Tamanho total: {len(payload)} bytes.")
            logging.info(f"Mapeamento: Nonce extraido: {nonce.hex()}")
            
            # Decifrar (Metadados AAD: IP do cliente bytes)
            aad = addr[0].encode()
            
            try:
                plaintext = cipher.decrypt(nonce, ciphertext, aad)
                logging.info(f"MENSAGEM SECRETA LIDA COM SUCESSO: '{plaintext.decode()}'")
            except Exception as e:
                logging.error(f"Falha ao decifrar a mensagem: {str(e)}")

    logging.info("Fluxo one-shot do Servidor concluido e finalizando em sucesso.")

if __name__ == "__main__":
    main()
