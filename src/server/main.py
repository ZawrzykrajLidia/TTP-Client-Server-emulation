## @package server.main
# @brief Main executable script for the Server.
#
# This module initializes and starts the Server, which acts as the 
# Hospital Database. It listens for incoming TCP connections
# from the Doctor (Client) and communicates with the Trusted Third 
# Party (TTP) to handle service requests, authentication, and secure data exchange.

import sys
import os
import json
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import socket
from common.config import SERVER_PORT, BUFFER_SIZE, TTP_PORT, DISCOVERY_TTP_PORT
from common.logger import setup_logger
from common.crypto_utils import generate_rsa_key_pair, generate_id
from common.network_utils import start_discovery_responder, discover_service

## @var server_logger
#  @brief Logger instance for the Hospital Server application.
#  @details Records server events, incoming client connections, and debugging 
#  information into the server log file with exact timestamps.
server_logger = setup_logger("SERVER", "../../logs/server.log")
server_logger.info("Starting server...")

## @var server_private_key
# @brief The PEM-encoded RSA private key of the Server.
server_private_key = None

## @var server_public_key
# @brief The PEM-encoded RSA public key of the Server.
server_public_key = None

## @var server_id
#  @brief The unique generated identifier for the Server.
server_id = None

## @var server_certificate
#  @brief The X.509 certificate issued to the Server by the TTP.
server_certificate = None

def register_with_ttp():
    """!
    @brief Registers the Server with the TTP.

    @details This function generates an RSA key pair and a unique ID for 
    the Hospital Server. It constructs a JSON payload containing its login 
    action, ID, and public key, sends it to the TTP, and saves the received 
    X.509 certificate.
    """
    global server_private_key, server_public_key, server_id, server_certificate

    server_logger.info("Generating RSA key pair for Server...")
    server_private_key, server_public_key = generate_rsa_key_pair()
    server_logger.info("RSA key pair generated successfully.")
    server_id = generate_id("Hospital Server")

    payload = {
        "action": "login",
        "id": server_id,
        "public_key": server_public_key.decode("utf-8")
    }

    server_logger.info(f"Discovering TTP service...")
    ttp_ip = discover_service("TTP", DISCOVERY_TTP_PORT, server_logger)
    
    if ttp_ip is None:
        raise ConnectionRefusedError("Could not discover TTP service")
    
    server_logger.info(f"Connecting to TTP at {ttp_ip}:{TTP_PORT} for registration...")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
        client_socket.connect((ttp_ip, TTP_PORT))
        client_socket.sendall(json.dumps(payload).encode("utf-8"))
        
        response = client_socket.recv(BUFFER_SIZE)
        server_certificate = response

        server_logger.info("Received X.509 certificate from TTP")

def query_ttp(query_payload):
    """!
    @brief Sends a query to the TTP and returns the response.

    @details This function discovers the TTP service, connects to it, sends a JSON-encoded
    query payload, and waits for the response.

    @param query_payload A dictionary containing the query parameters to be sent to the TTP.
    @return The response received from the TTP, decoded from bytes to a string.
    """
    server_logger.info(f"Querying TTP with payload: {query_payload}")
    ttp_ip = discover_service("TTP", DISCOVERY_TTP_PORT, server_logger)
    
    if ttp_ip is None:
        server_logger.error("Could not discover TTP service for query")
        return None
    
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
        client_socket.connect((ttp_ip, TTP_PORT))
        client_socket.sendall(json.dumps(query_payload).encode("utf-8"))
        response = client_socket.recv(BUFFER_SIZE)
    return response

def handle_clinet_request(request_data):
    """!
    @brief Handles a client request by validating the client's certificate.

    @details This function extracts the client's certificate from the request data
    and sends a validation request to the TTP. It then processes the TTP's response
    to determine if the client is authenticated.

    @param request_data A dictionary containing the client's request data, including the certificate.
    @return A dictionary containing the result of the authentication process, including any session key if authenticated.
    """
    client_cert = request_data["certificate"]

    validation_payload = {
        "action": "validate_client",
        "client_certificate" : client_cert,
        "server_id": server_id
    }

    ttp_response = query_ttp(validation_payload)

    if ttp_response["status"] == "authenticated":
        session_key = ttp_response["session_key"]
    else:
        return {"error": "Client authentication failed"}

def start_server():
    """!
    @brief Starts the Server socket and enters the main listening loop.
    
    Creates a TCP socket (IPv4) and binds it to the server host and port defined 
    in the common configuration. The server runs in an infinite loop, accepting 
    incoming connections from Clients or the TTP, reading data up to the 
    configured buffer size, logging the received messages, and sending 
    a basic acknowledgment (ACK). Before starting the listening loop, it ensures
    the server is registered with the TTP.
    """
    try:
        register_with_ttp()
    except ConnectionRefusedError as e:
        server_logger.error(f"Failed to register with TTP. Details: {e}")
        return

    # Start UDP discovery responder
    start_discovery_responder(5003, "SERVER", server_logger)

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sever_socket:
        sever_socket.bind(("0.0.0.0", SERVER_PORT))
        sever_socket.listen()
        server_logger.info(f"Server listening on 0.0.0.0:{SERVER_PORT}")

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
