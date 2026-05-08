## @package ttp.main
# @brief Main executable script for the Trusted Third Party (TTP) server.
#
# This module initializes and starts the TTP server, which acts as the 
# National Health Identity Provider. It listens for incoming TCP connections
# from the Doctor (Client) and the Hospital Database (Server) to handle authentication
# certificate issuance and session key distribution.

import sys
import os
import json
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import socket
from common.config import TTP_PORT, BUFFER_SIZE
from common.logger import setup_logger
from common.crypto_utils import generate_rsa_key_pair, issue_x509_certificate, generate_aes_session_key, rsa_encrypt
from common.network_utils import start_discovery_responder
from cryptography import x509
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives import hashes
import datetime

## @var ttp_logger
# @brief Logger instance for the TTP server.
# @details Records server events, connections, and debugging information
# into the log file with exact timestamps.
ttp_logger = setup_logger("TTP_SERVER", "../../logs/ttp.log")
ttp_logger.info("Starting TTP server...")

## @var ttp_private_key
# @brief The PEM-encoded RSA private key of the TTP.
# @details Used to sign X.509 certificates for the Client and Server.
ttp_private_key = None

## @var ttp_public_key
# @brief The PEM-encoded RSA public key of the TTP.
# @details Distributed to the Client and Server for encrypting initial communication 
# and verifying TTP's signatures.
ttp_public_key = None

## @var registered_clients
# @brief Dictionary storing registered clients' certificates and public keys.
registered_clients  = {}

def verify_certificate(certificate_pem: bytes):
    """!
    @brief Verify the authenticity of a client's certificate.

    @details This function checks if the provided certificate was issued by the ttp, is valid and not expired.
    
    @param certificate_pem The X.509 certificate in the PEM format.
    @return True if valid, False otherwise.
    """
    try:
        cert = x509.load_pem_x509_certificate(certificate_pem)

        now = datetime.datetime.now(datetime.timezone.utc)

        if cert.not_valid_before_utc > now:
            ttp_logger.warning("Certificate is expired or not yet valid")
            return False
        
        if cert.not_valid_after_utc < now:
            ttp_logger.warning("Certificate is expired")
            return False

        issuer_cn = cert.issuer.get_attributes_for_oid(x509.NameOID.COMMON_NAME)[0].value
        if issuer_cn != "National Health Identity Provider (TTP)":
            ttp_logger.warning("Certificate issuer is not trusted")
            return False
        
        try:
            ttp_public_key_obj = serialization.load_pem_public_key(ttp_public_key)
            ttp_public_key_obj.verify(cert.signature, cert.tbs_certificate_bytes, hashes.SHA256())
            ttp_logger.info("Certificat signature verified successfully")
            return True

        except Exception as e:
            ttp_logger.error(f"Certificate signature verification failed: {e}")
            return False

    except Exception as e:
        ttp_logger.error(f"Failed to load certificate: {e}")
        return False

def extract_client_id(certificate_pem: bytes):
    """!
    @brief Extracts the client ID (CN) from a certificate.

    @param certificate_pem The X.509 certificate in PEM format.
    @return The client's ID (CN) or None if extraction fails.
    """
    try:
        cert = x509.load_pem_x509_certificate(certificate_pem)
        client_id = cert.subject.get_attributes_for_oid(x509.NameOID.COMMON_NAME)[0].value
        ttp_logger.info(f"Extracted client ID from certificate: {client_id}")
        return client_id
    except Exception as e:
        ttp_logger.error(f"Failed to extract client ID from certificate: {e}")
        return None

def validate_client(client_certificate, server_public_key):
    """!
    @brief Validates a client during service request.
    
    @param client_certififcate The client's X.509 certificate in PEM format.
    @param server_public_key The Server's public key in PEM format.
    @return A dictionary containing the authentication status and encrypted session keys if authenticated.
    """
    if verify_certificate(client_certificate):
        client_id = extract_client_id(client_certificate)
        if client_id in registered_clients:
            session_key = generate_aes_session_key()

            client_public_key = registered_clients[client_id]["public_key"]
            encrypted_session_key_for_client = rsa_encrypt(client_public_key, session_key)
            encrypted_session_key_for_server = rsa_encrypt(server_public_key, session_key)

            ttp_logger.info(f"Client {client_id} authenticated successfully. Session key generated and encrypted for client and server.")
            
            return {
                "status": "authenticated",
                "session_key_client": encrypted_session_key_for_client.hex(),
                "session_key_server": encrypted_session_key_for_server.hex(),
                "client_id": client_id
            }
    ttp_logger.warning("Client authentication failed. Invalid certificate.")
    return {"status": "rejected"}

def start_ttp_server():
    """!
    @brief Starts the TTP socket server and enters the listening loop.
    
    Creates a TCP socket (IPv4) and binds it to the host and port defined 
    in the common configuration. The server runs in an infinite loop, accepting 
    incoming connections, reading data up to the configured buffer size.
    It parses incoming JSON payloads to identify login requests and securely 
    issues X.509 certificates based on the provided public keys.
    """
    global ttp_private_key, ttp_public_key

    ttp_logger.info("Generating RSA key pair for TTP...")
    ttp_private_key, ttp_public_key = generate_rsa_key_pair()
    ttp_logger.info("RSA key pair generated successfully.")

    # Start UDP discovery responder
    start_discovery_responder(5002, "TTP", ttp_logger)

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sever_socket:
        sever_socket.bind(("0.0.0.0", TTP_PORT))
        sever_socket.listen()
        ttp_logger.info(f"TTP server listening on 0.0.0.0:{TTP_PORT}")

        while True:
            conn, addr = sever_socket.accept()
            with conn:
                ttp_logger.info(f"Connected by {addr}")
                
                data = conn.recv(BUFFER_SIZE)
                if not data:
                    break

                try:
                    payload = json.loads(data.decode("utf-8"))
                    ttp_logger.debug(f"Received payload: {payload}")

                    if payload.get("action") == "login":
                        requester_id = payload.get("id")
                        requester_public_key = payload.get("public_key").encode("utf-8")

                        registered_clients[requester_id] = {
                            "public_key": requester_public_key,
                            "registered_at": datetime.datetime.now()
                        }

                        ttp_logger.info(f"Registered new client: {requester_id}")

                        ttp_logger.info(f"Issuing certificate for ID: {requester_id}")

                        certificate = issue_x509_certificate(
                            subject_name=requester_id,
                            subject_public_key_pem=requester_public_key,
                            issuer_name="National Health Identity Provider (TTP)",
                            issuer_private_key_pem=ttp_private_key
                        )

                        conn.sendall(certificate)
                        ttp_logger.info(f"Certificate issued and sent to {requester_id}")

                    elif payload.get("action") == "validate_client":
                        client_cert = payload.get("client_certificate").encode("utf-8")
                        server_id = payload.get("server_id")
                        server_public_key = payload.get("server_public_key").encode("utf-8")

                        validation_result = validate_client(client_cert, server_public_key)
                        conn.sendall(json.dumps(validation_result).encode("utf-8"))
                        ttp_logger.info(f"Validation result sent to {server_id}")

                    else:
                        ttp_logger.warning(f"Unknown action received: {payload.get('action')}")
                        conn.sendall(b"Error: Unknown action")
                
                except json.JSONDecodeError:
                    ttp_logger.error("Failed to decode JSON payload")
                    conn.sendall(b"Error: Invalid JSON format")
                except Exception as e:
                    ttp_logger.error(f"Error while processing request: {e}")
                    conn.sendall(b"ERROR: Internal TTP Error")

if __name__ == "__main__":
    start_ttp_server()
