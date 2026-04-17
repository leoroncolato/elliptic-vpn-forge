import socket
import logging
import sys
import time

from crypto.ecdh import ECDH
from crypto.kdf import derive_key
from crypto.chacha20 import ChaCha20Cipher

logging.basicConfig(level=logging.INFO, format="%(asctime)s - CLIENT - %(levelname)s - %(message)s")

def main():
    logging.info("Inicializando Aplicativo de Mensagens (Cliente)...")
    
    # Tentativa de descobrir e conectar ao servidor na rede VPN (10.8.0.2 ou 3)
    target_ips = ['10.8.0.2', '10.8.0.3']
    target_port = 5000
    
    client_socket = None
    connected_ip = None
    
    # Aguarda ativacao do tunel pingando as portas
    for attempt in range(40):
        for ip in target_ips:
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(2)
                s.connect((ip, target_port))
                client_socket = s
                connected_ip = ip
                break
            except Exception:
                pass
        
        if client_socket:
            break
            
        logging.info("Aguardando servidor subir na interface VPN 10.8.0.x...")
        time.sleep(3)
        
    if not client_socket:
        logging.error("Nao foi possivel encontrar o Servidor na rede OpenVPN.")
        sys.exit(1)
        
    logging.info(f"Conectado ao Servidor pelo tunel seguro no IP: {connected_ip}")
    
    # Inicializa ECDH
    ecdh = ECDH()
    my_pub_key = ecdh.get_public_key_bytes()
    logging.info("Chave publica local (Cliente) gerada.")
    
    with client_socket:
        # FASE 1: Enviar chave publica
        client_socket.sendall(my_pub_key)
        logging.info("Chave publica enviada ao Servidor.")
        
        # FASE 2: Receber chave publica do servidor
        server_pub_key = client_socket.recv(1024)
        logging.info("Chave publica do Servidor recebida.")
        
        # Computar segredo
        shared_secret = ecdh.compute_shared_secret(server_pub_key)
        logging.info(f"Segredo Compartilhado derivado no Cliente: {shared_secret.hex()[:16]}...")
        
        # Derivar chave
        sym_key = derive_key(shared_secret, info=b"securelink-vpn-demo")
        logging.info(f"Chave Simetrica ChaCha20 gerada: {sym_key.hex()[:16]}...")
        
        # Obter o proprio IP na VPN para validar os metadados (como visto pelo servidor)
        my_vpn_ip = client_socket.getsockname()[0]
        aad = my_vpn_ip.encode()
        
        cipher = ChaCha20Cipher(sym_key)
        
        # Processar envio da mensagem
        secret_msg = b"Transferencia de fundos confidencial! (Unidade Norte -> Sul)"
        nonce, ciphertext = cipher.encrypt(secret_msg, aad)
        
        logging.info(f"Mensagem original a enviar: '{secret_msg.decode()}'")
        logging.info(f"Nonce utilizado (12 bytes): {nonce.hex()}")
        logging.info(f"Enviando criptograma e tag ao servidor pelo canal...")
        
        # Payload contem o os 12 bytes do nonce e em seguida o ciphetext (que contem a tag embutida)
        payload = nonce + ciphertext
        client_socket.sendall(payload)
        
    logging.info("Mensagem enviada! Fluxo one-shot do Cliente finalizado com sucesso.")

if __name__ == "__main__":
    main()
