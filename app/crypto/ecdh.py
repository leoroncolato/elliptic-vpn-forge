import logging
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import serialization

logger = logging.getLogger(__name__)

class ECDH:
    """Implementa a abstração do Algoritmo de Troca de Chaves ECDH (Curva P-256)."""
    
    def __init__(self):
        """Gera um par de chaves efêmero P-256 no momento da instanciaçao."""
        logger.info("Gerando par de chaves ECDH efêmeras P-256.")
        self._private_key = ec.generate_private_key(ec.SECP256R1())
    
    def get_public_key_bytes(self) -> bytes:
        """Serializa e retorna a chave pública em bytes brutos (PEM)."""
        pub_key = self._private_key.public_key()
        return pub_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
    
    def compute_shared_secret(self, peer_public_key_bytes: bytes) -> bytes:
        """Computa o segredo derivado usando a própria chave privada e a pública do par."""
        peer_pub_key = serialization.load_pem_public_key(peer_public_key_bytes)
        logger.info("Computando segredo compartilhado ECDH.")
        shared_secret = self._private_key.exchange(ec.ECDH(), peer_pub_key)
        return shared_secret
