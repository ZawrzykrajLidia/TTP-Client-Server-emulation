from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import rsa , padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography import x509
import time, os, secrets
import datetime


def generate_rsa_key_pair():
    """!
    @brief Generates an RSA key pair with a 4096-bit key length.

    The private key is encrypted with a deafult password ("password)
    and serialized using PKCS8. The public key is serialized 
    using SubjectPublicKeyInfo format.

    @return A tuple containing the PEM-encoded private key and public key.    
    """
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
    """!
    @brief Generates a public User/Server ID using a secure hash algorithm (SHA-256).

    Combines the providded identifier string, the current timestamp, and 16 random
    bytes to create a unique, cryptographically secure hash.

    @param identifier A base string indentifier
    @return A hexadecimal string representing the generated ID.
    """
    timestamp = str(time.time_ns()).encode("utf-8")
    random_bytes = os.urandom(16)
    digest = hashes.Hash(hashes.SHA256())
    digest.update(identifier.encode("utf-8"))
    digest.update(timestamp)
    digest.update(random_bytes)
    return digest.finalize().hex()

def generate_aes_session_key():
    """!
    @brief Generates a pseudorandom session key for AES algorithm.

    Generates a 256-bit (32 bytes) key using a cryptographically secure 
    pseudorandom number generator.

    @return 32 random bytes representing the AES session key.
    """
    return secrets.token_bytes(32)

def issue_x509_certificate(subject_name: str, subject_public_key_pem: bytes,
                            issuer_name: str, issuer_private_key_pem: bytes,
                            password: bytes = b"password"):
    """!
    @brief Issues an X.509 public key certificate.

    Creates and signs a certificate for a given subject (User or Server) using 
    the issuer's (TTP's) private key. The certificate is valid for 30 days.

    @param subject_name The common name (CN) for the certificate's subject.
    @param subject_public_key_pem The PEM-encoded public key of the subject.
    @param issuer_name The common name (CN) for the certificate's issuer.
    @param issuer_private_key_pem The issuer's private key in PEM format.
    @param password The password used to decrypt the issuer's private key (default: b"password").
    @return The generated X.509 certificate in PEM format.
    """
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
    """!
    @brief Encrypts data using an RSA public key.
    
    Uses OAEP padding with the SHA-256 algorithm.
    
    @param public_key_pem The recipient's public key in PEM format.
    @param data The plaintext data to be encrypted (bytes).
    @return The encrypted ciphertext (bytes).
    """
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
    """!
    @brief Decrypts data using an RSA private key.

    Uses OAEP padding with the SHA-256 algorithm.

    @param private_key_pem The recipient's private key in PEM format.
    @param ciphertext The encrypted ciphertext to be decrypted (bytes).
    @param password The password used to decrypt the private key (default: b"password").
    @return The decrypted plaintext (bytes).
    """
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
    """!
    @brief Encrypts data using AES in CBC mode.
    
    Generates a random 16-byte Initialization Vector (IV) and applies PKCS7 
    padding to the plaintext before encryption. The IV is prepended to the 
    resulting ciphertext.
    
    @param session_key The 256-bit AES session key (bytes).
    @param plaintext The data to be encrypted (bytes).
    @return The IV followed by the encrypted ciphertext (bytes).
    """
    iv = os.urandom(16)
    cipher = Cipher(algorithms.AES(session_key), modes.CBC(iv))
    encryptor = cipher.encryptor()
    padder = padding.PKCS7(algorithms.AES.block_size).padder()
    padded_data = padder.update(plaintext) + padder.finalize()
    ciphertext = iv + encryptor.update(padded_data) + encryptor.finalize()
    return ciphertext

def aes_decrypt(session_key: bytes, ciphertext_with_iv: bytes):
    """!
    @brief Decrypts data using AES in CBC mode.
    
    Extracts the 16-byte Initialization Vector (IV) from the beginning of the 
    ciphertext, decrypts the remaining data, and removes the PKCS7 padding.
    
    @param session_key The 256-bit AES session key (bytes).
    @param ciphertext_with_iv The encrypted data with the prepended IV (bytes).
    @return The decrypted plaintext data (bytes).
    """
    iv = ciphertext_with_iv[:16]
    ciphertext = ciphertext_with_iv[16:]
    cipher = Cipher(algorithms.AES(session_key), modes.CBC(iv))
    decryptor = cipher.decryptor()
    padded_data = decryptor.update(ciphertext) + decryptor.finalize()
    unpadder = padding.PKCS7(algorithms.AES.block_size).unpadder()
    plaintext = unpadder.update(padded_data) + unpadder.finalize()
    return plaintext