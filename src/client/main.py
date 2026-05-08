## @package client.main
# @brief Main executable script for the Doctor's Client application.
#
# This module initializes the Doctor's Client application, generates its cryptographic 
#  keys, registers with the Trusted Third Party (TTP) to obtain an X.509 
#  certificate, and handles communication with the Hospital Server.

import sys
import os
import json
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import socket
from common.config import TTP_PORT, SERVER_PORT, BUFFER_SIZE, DISCOVERY_TTP_PORT, DISCOVERY_SERVER_PORT
from common.logger import setup_logger
from common.network_utils import discover_service
from common.crypto_utils import generate_rsa_key_pair, generate_id

## @var client_logger
#  @brief Logger instance for the Doctor's Client application.
client_logger = setup_logger("CLIENT", "../../logs/client.log")

## @var client_private_key
# @brief The PEM-encoded RSA private key of the Client.
client_private_key = None

## @var client_public_key
# @brief The PEM-encoded RSA public key of the Client.
client_public_key = None

## @var client_id
# @brief Unique identifier for the Client.
client_id = None

## @var client_cert
# @brief The X.509 certificate issued to the Client by the TTP.
client_cert = None

def register_with_ttp():
    """!
    @brief Registers the Client with the TTP.

    @detals This function generates an RSA key pair for the Client, creates a unique identifier.
    It then constructs a JSON payload containing the action "login", 
    the generated ID, and the public key, and sends it to the TTP server. 
    Finally, it receives and stores the X.509 certificate issued by the TTP.
    """
    global client_private_key, client_public_key, client_id, client_cert

    client_logger.info("Generating RSA key pair for Client...")
    client_private_key, client_public_key = generate_rsa_key_pair()
    client_logger.info("RSA key pair generated successfully.")
    client_id = generate_id("Doctor's Client")

    payload = {
        "action": "login",
        "id": client_id,
        "public_key": client_public_key.decode("utf-8")
    }

    data_to_send = json.dumps(payload).encode("utf-8")

    client_logger.info(f"Discovering TTP service...")
    ttp_ip = discover_service("TTP", DISCOVERY_TTP_PORT, client_logger)
    
    if ttp_ip is None:
        raise ConnectionRefusedError("Could not discover TTP service")
    
    client_logger.info(f"Connecting to TTP at {ttp_ip}:{TTP_PORT} for registration...")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
        client_socket.connect((ttp_ip, TTP_PORT))
        client_socket.sendall(data_to_send)
        
        response = client_socket.recv(BUFFER_SIZE)
        client_cert = response

        client_logger.info("Received X.509 certificate from TTP")

def send_to_server(data: bytes):
    """!
    @brief Sends data to the Hospital Server.
    
    @details Discovers the Hospital Server via UDP broadcast, connects to it via TCP socket,
    sends the provided data, and waits for a response.
    
    @param data The data payload (bytes) to be sent to the server.
    @return The response data (bytes) received from the server.
    """
    client_logger.info(f"Discovering Server service...")
    server_ip = discover_service("SERVER", DISCOVERY_SERVER_PORT, client_logger)
    
    if server_ip is None:
        client_logger.error("Could not discover Server service")
        return None
    
    client_logger.info(f"Connecting to Server at {server_ip}:{SERVER_PORT}...")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
        client_socket.connect((server_ip, SERVER_PORT))
        client_socket.sendall(data)
        
        response = client_socket.recv(BUFFER_SIZE)
        client_logger.debug(f"Response from Server: {response.decode()}")
        return response

def request_service(service_name):
    payload = {
        "action": "request_sevice",
        "service": service_name,
        "certificate": client_cert,
        "client_id": client_id
    }
    response = send_to_server(json.dumps(payload.encode()))

if __name__ == "__main__":
    client_logger.info("Starting Doctor's Client application...")

    try:
        print("Registering with TTP...")
        register_with_ttp()
        
        print("Testing connection to Hospital Server...")
        send_to_server(b"Hello Server, this is Doctor's Client!")
        
        print("Client operations completed successfully.")
        
    except ConnectionRefusedError as e:
        client_logger.error(f"Connection failed. Details: {e}")
        print(f"Error: {e}")