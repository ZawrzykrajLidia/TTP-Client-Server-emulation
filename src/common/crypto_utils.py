from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import rsa , padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography import x509
import time, os, secrets
import datetime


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

def issue_x509_certificate(subject_name: str, subject_public_key_pem: bytes,
                            issuer_name: str, issuer_private_key_pem: bytes,
                            password: bytes = b"password"):
    subject_public_key = serialization.load_pem_public_key(subject_public_key_pem)
    issuer_private_key = serialization.load_pem_private_key(issuer_private_key_pem, password=password)
    subject = x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, subject_name)])
    issuer = x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, issuer_name)])
    
    cert = x509.CertificateBuilder().subject_name(
        subject
    ).issuer_name(
        issuer
    ).public_key(
        subject_public_key
    ).serial_number(
        x509.random_serial_number()
    ).not_valid_before(
        datetime.datetime.now(datetime.timezone.utc)
    ).not_valid_after(
        datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=30)
    ).add_extension(
        x509.BasicConstraints(ca=False, path_length=None), critical=True,
    ).add_extension(
        x509.KeyUsage(
            digital_signature=True,
            content_commitment=False,
            key_encipherment=True,
            data_encipherment=False,
            key_agreement=False,
            key_cert_sign=False,
            crl_sign=False,
            encipher_only=False,
            decipher_only=False
        ),
        critical=True,
    ).sign(
        issuer_private_key, hashes.SHA256())

    return cert.public_bytes(serialization.Encoding.PEM)

def rsa_encrypt(public_key_pem: bytes, data: bytes):
    public_key = serialization.load_pem_public_key(public_key_pem)
    ciphertext = public_key.encrypt(
        data,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
    return ciphertext

def rsa_decrypt(private_key_pem: bytes, ciphertext: bytes, password: bytes = b"password"):
    private_key_pem = serialization.load_pem_private_key(private_key_pem, password=password)
    plaintext = private_key_pem.decrypt(
        ciphertext,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
    return plaintext

def aes_encrypt(session_key: bytes, plaintext: bytes):
    iv = os.urandom(16)
    cipher = Cipher(algorithms.AES(session_key), modes.CBC(iv))
    encryptor = cipher.encryptor()
    padder = padding.PKCS7(algorithms.AES.block_size).padder()
    padded_data = padder.update(plaintext) + padder.finalize()
    ciphertext = iv + encryptor.update(padded_data) + encryptor.finalize()
    return ciphertext

def aes_decrypt(session_key: bytes, ciphertext_with_iv: bytes):
    iv = ciphertext_with_iv[:16]
    ciphertext = ciphertext_with_iv[16:]
    cipher = Cipher(algorithms.AES(session_key), modes.CBC(iv))
    decryptor = cipher.decryptor()
    padded_data = decryptor.update(ciphertext) + decryptor.finalize()
    unpadder = padding.PKCS7(algorithms.AES.block_size).unpadder()
    plaintext = unpadder.update(padded_data) + unpadder.finalize()
    return plaintext