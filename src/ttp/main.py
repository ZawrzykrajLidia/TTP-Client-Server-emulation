## @package ttp.main
# @brief Main executable script for the Trusted Third Party (TTP) server.
#
# This module initializes and starts the TTP server, which acts as the 
# National Health Identity Provider. It listens for incoming TCP connections
# from the Doctor (Client) and the Hospital Database (Server) to handle authentication
# certificate issuance and session key distribution.

import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import socket
from common.config import TTP_HOST, TTP_PORT, BUFFER_SIZE
from common.logger import setup_logger

## @var ttp_logger
# @brief Logger instance for the TTP server.
# @details Records server events, connections, and debugging information
# into the log file with exact timestamps.
ttp_logger = setup_logger("TTP_SERVER", "../../logs/ttp.log")
ttp_logger.info("Starting TTP server...")

def start_ttp_server():
    """!
    @brief Starts the TTP socket server and enters the listening loop.
    
    Creates a TCP socket (IPv4) and binds it to the host and port defined 
    in the common configuration. The server runs in an infinite loop, accepting 
    incoming connections, reading data up to the configured buffer size, 
    logging the received messages, and sending a basic acknowledgment (ACK).
    """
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

                ttp_logger.debug(f"Received data: {data.decode()}")

                conn.sendall(b"ACK")

if __name__ == "__main__":
    start_ttp_server()
