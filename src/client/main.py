import sys
import os
import json
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import socket
from common.config import TTP_HOST, TTP_PORT, SERVER_HOST, SERVER_PORT, BUFFER_SIZE
from common.logger import setup_logger

from common.crypto_utils import generate_rsa_key_pair, generate_id

client_logger = setup_logger("CLIENT", "../../logs/client.log")

client_private_key = None
client_public_key = None
client_id = None
client_cert = None

def register_with_ttp():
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

    client_logger.info(f"Connecting to TTP at {TTP_HOST}:{TTP_PORT} for registration...")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
        client_socket.connect((TTP_HOST, TTP_PORT))
        client_socket.sendall(data_to_send)
        
        response = client_socket.recv(BUFFER_SIZE)
        client_cert = response

        client_logger.info("Received X.509 certificate from TTP")

def send_to_server(data: bytes):
    client_logger.info(f"Connecting to Server at {SERVER_HOST}:{SERVER_PORT}...")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
        client_socket.connect((SERVER_HOST, SERVER_PORT))
        client_socket.sendall(data)
        
        response = client_socket.recv(BUFFER_SIZE)
        client_logger.debug(f"Response from Server: {response.decode()}")
        return response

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