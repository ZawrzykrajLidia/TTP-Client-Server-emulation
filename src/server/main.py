## @package server.main
# @brief Main executable script for the Server.
#
# This module initializes and starts the Server, which acts as the 
# Hospital Database. It listens for incoming TCP connections
# from the Doctor (Client) and communicates with the Trusted Third 
# Party (TTP) to handle service requests, authentication, and secure data exchange.

import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import socket
from common.config import SERVER_HOST, SERVER_PORT, BUFFER_SIZE
from common.logger import setup_logger

## @var server_logger
#  @brief Logger instance for the Hospital Server application.
#  @details Records server events, incoming client connections, and debugging 
#  information into the server log file with exact timestamps.
server_logger = setup_logger("SERVER", "../../logs/server.log")
server_logger.info("Starting server...")

def start_server():
    """!
    @brief Starts the Server socket and enters the main listening loop.
    
    Creates a TCP socket (IPv4) and binds it to the server host and port defined 
    in the common configuration. The server runs in an infinite loop, accepting 
    incoming connections from Clients or the TTP, reading data up to the 
    configured buffer size, logging the received messages, and sending 
    a basic acknowledgment (ACK).
    """
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sever_socket:
        sever_socket.bind((SERVER_HOST, SERVER_PORT))
        sever_socket.listen()
        server_logger.info(f"Server listening on {SERVER_HOST}:{SERVER_PORT}")

        while True:
            conn, addr = sever_socket.accept()
            with conn:
                server_logger.info(f"Connected by {addr}")
                
                data = conn.recv(BUFFER_SIZE)
                if not data:
                    break

                server_logger.debug(f"Received data: {data.decode()}")

                conn.sendall(b"ACK")

if __name__ == "__main__":
    start_server()
