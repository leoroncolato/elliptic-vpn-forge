import logging
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

logger = logging.getLogger(__name__)

def derive_key(shared_secret: bytes, salt: bytes = None, info: bytes = b"handshake data") -> bytes:
    """Implementa KDF usando HKDF de SHA256 no modo hazmat para esticar o segredo ECDH."""
    logger.info("Derivando chave simetrica usando HKDF-SHA256 longo de 32 bytes.")
    hkdf = HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        info=info,
    )
    return hkdf.derive(shared_secret)
