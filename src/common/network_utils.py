## @package common.network_utils
# @brief Network utility functions for UDP Broadcast Auto-Discovery.
#
# This module provides functions to enable dynamic service discovery on the local network
# using UDP broadcast. Services can advertise themselves, and clients can discover
# service locations without relying on hardcoded IP addresses.

import socket
import threading
from typing import Optional

## @var DISCOVERY_BUFFER_SIZE
# @brief Buffer size for UDP discovery messages.
DISCOVERY_BUFFER_SIZE = 1024

## @var DISCOVERY_TIMEOUT
# @brief Timeout (in seconds) for waiting on discovery responses.
DISCOVERY_TIMEOUT = 2

def start_discovery_responder(port: int, identifier: str, logger=None) -> threading.Thread:
    """!
    @brief Starts a UDP discovery responder in a background thread.
    
    @details This function creates a UDP socket bound to 0.0.0.0 on the specified port
    and listens for discovery requests containing the specified identifier. When a
    matching request is received, it responds to the sender with an acknowledgment string.
    The responder runs in a daemon background thread.
    
    @param port The UDP port to listen on.
    @param identifier The identifier string to listen for (e.g., "DISCOVER_TTP").
    @param logger Optional logger instance for logging responder events.
    @return The background thread object.
    """
    def responder_task():
        """!
        @brief The main responder task running in the background thread.
        """
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.bind(("0.0.0.0", port))
            
            if logger:
                logger.info(f"Discovery responder started on port {port} with identifier '{identifier}'")
            
            while True:
                try:
                    data, addr = sock.recvfrom(DISCOVERY_BUFFER_SIZE)
                    received_message = data.decode("utf-8", errors="ignore").strip()
                    
                    if received_message == identifier:
                        response = f"ACK_{identifier}".encode("utf-8")
                        sock.sendto(response, addr)
                        
                        if logger:
                            logger.debug(f"Discovery request from {addr[0]}:{addr[1]}, sent ACK")
                    
                except Exception as e:
                    if logger:
                        logger.error(f"Error in discovery responder: {e}")
        
        except Exception as e:
            if logger:
                logger.error(f"Failed to start discovery responder: {e}")
    
    responder_thread = threading.Thread(target=responder_task, daemon=True)
    responder_thread.start()
    
    return responder_thread


def discover_service(identifier: str, port: int, logger=None) -> Optional[str]:
    """!
    @brief Discovers a service on the local network using UDP broadcast.
    
    @details This function creates a UDP socket, enables the broadcast option,
    and sends a broadcast discovery message on the specified port. It waits for
    an acknowledgment response from a service with the matching identifier, and
    returns the IP address of the responder.
    
    @param identifier The identifier string to search for (e.g., "DISCOVER_TTP").
    @param port The UDP port to broadcast on.
    @param logger Optional logger instance for logging discovery events.
    @return The IP address of the discovered service, or None if discovery fails.
    """
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        sock.settimeout(DISCOVERY_TIMEOUT)
        
        broadcast_message = identifier.encode("utf-8")
        
        if logger:
            logger.info(f"Broadcasting discovery request for '{identifier}' on port {port}")
        
        sock.sendto(broadcast_message, ("255.255.255.255", port))
        
        try:
            response, addr = sock.recvfrom(DISCOVERY_BUFFER_SIZE)
            service_ip = addr[0]
            
            if logger:
                logger.info(f"Discovery successful: '{identifier}' found at {service_ip}")
            
            sock.close()
            return service_ip
        
        except socket.timeout:
            if logger:
                logger.warning(f"Discovery timeout: No response for '{identifier}' on port {port}")
            sock.close()
            return None
    
    except Exception as e:
        if logger:
            logger.error(f"Discovery failed for '{identifier}': {e}")
        return None
