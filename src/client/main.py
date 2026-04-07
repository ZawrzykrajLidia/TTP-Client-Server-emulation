import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import socket
from common.config import TTP_HOST, TTP_PORT, SERVER_HOST, SERVER_PORT, BUFFER_SIZE
from common.logger import setup_logger

client_logger = setup_logger("CLIENT", "../../logs/client.log")

def send_to_ttp(data: bytes):
    client_logger.info(f"Connecting to TTP at {TTP_HOST}:{TTP_PORT}...")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
        client_socket.connect((TTP_HOST, TTP_PORT))
        client_socket.sendall(data)
        
        response = client_socket.recv(BUFFER_SIZE)
        client_logger.debug(f"Response from TTP: {response.decode()}")
        return response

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
        print("Testing connection to TTP...")
        send_to_ttp(b"Hello TTP, this is Doctor's Client!")
        
        print("Testing connection to Hospital Server...")
        send_to_server(b"Hello Server, this is Doctor's Client!")
        
        print("Network environment is set up correctly!")
        
    except ConnectionRefusedError as e:
        client_logger.error(f"Connection failed. Is the server running? Details: {e}")
        print(f"Error: {e}")