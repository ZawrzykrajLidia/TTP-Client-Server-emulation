from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives import hashes
import time, os, secrets


def generate_rsa_key_pair():
    private_key = rsa.generate_private_key(65537, 4096)

    private_kep_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.BestAvailableEncryption(b"password"),
    )

    public_key = private_key.public_key()

    public_key_pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )

    return private_kep_pem, public_key_pem


def generate_id(identifier: str):
    timestamp = str(time.time_ns()).encode("utf-8")
    random_bytes = os.urandom(16)
    digest = hashes.Hash(hashes.SHA256())
    digest.update(identifier.encode("utf-8"))
    digest.update(timestamp)
    digest.update(random_bytes)
    return digest.finalize().hex()

def generate_aes_session_key():
    return secrets.token_bytes(32)