import os
import logging
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
from cryptography.exceptions import InvalidTag

logger = logging.getLogger(__name__)

class ChaCha20Cipher:
    """Implementa Cifragem Autenticada com Dados Associados via ChaCha20-Poly1305."""
    
    def __init__(self, key: bytes):
        if len(key) != 32:
            raise ValueError("ChaCha20Poly1305 exige uma chave de exatos 32 bytes.")
        self.chacha = ChaCha20Poly1305(key)
        
    def encrypt(self, plaintext: bytes, aad: bytes) -> tuple[bytes, bytes]:
        """Cifra a mensagem autenticada. Retorna (nonce, ciphertext+tag)."""
        # Nonce obrigatorio: 96 bits (12 bytes) unicos (gerados via CSPRNG de forma aleatoria)
        nonce = os.urandom(12)
        logger.info(f"Cifrando mensagem com nonce aleatorio: {nonce.hex()}")
        # O ciphertext inclui automaticamente o tag Poly1305 ao seu final (16 bytes)
        ciphertext = self.chacha.encrypt(nonce, plaintext, aad)
        return nonce, ciphertext
        
    def decrypt(self, nonce: bytes, ciphertext: bytes, aad: bytes) -> bytes:
        """Decifra a mensagem autenticada gerando InvalidTag se houver violacao."""
        try:
            logger.info(f"Decifrando mensagem (Nonce: {nonce.hex()}).")
            plaintext = self.chacha.decrypt(nonce, ciphertext, aad)
            logger.info("Autenticacao Poly1305 validada com sucesso.")
            return plaintext
        except InvalidTag:
            logger.critical("Falha de Autenticacao no tag Poly1305! Mensagem corrompida ou falsificada.")
            raise
