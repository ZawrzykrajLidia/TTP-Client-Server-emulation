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
from common.config import TTP_HOST, TTP_PORT, BUFFER_SIZE
from common.logger import setup_logger
from common.crypto_utils import generate_rsa_key_pair, issue_x509_certificate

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

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sever_socket:
        sever_socket.bind((TTP_HOST, TTP_PORT))
        sever_socket.listen()
        ttp_logger.info(f"TTP server listening on {TTP_HOST}:{TTP_PORT}")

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

                        ttp_logger.info(f"Issuing certificate for ID: {requester_id}")

                        certificate = issue_x509_certificate(
                            subject_name=requester_id,
                            subject_public_key_pem=requester_public_key,
                            issuer_name="National Health Identity Provider (TTP)",
                            issuer_private_key_pem=ttp_private_key
                        )

                        conn.sendall(certificate)
                        ttp_logger.info(f"Certificate issued and sent to {requester_id}")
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
