## @package config
# @brief Configuration constants for the TTP and Server applications.
#
# This module contains the port numbers and buffer size used for network 
# communication between the TTP, Server, and Client. IP addresses are
# discovered dynamically using UDP broadcast auto-discovery.

## @var TTP_PORT
#  @brief The port number on which the TTP server listens for incoming TCP connections.
TTP_PORT = 5000

## @var SERVER_PORT
## @brief The port number on which the Hospital Server listens for TCP connections.
SERVER_PORT = 5001

## @var BUFFER_SIZE
# @brief The size of the buffer used for receiving data over the network.
BUFFER_SIZE = 4096

## @var DISCOVERY_TTP_PORT
# @brief The UDP port used for discovering the TTP service.
DISCOVERY_TTP_PORT = 5002

## @var DISCOVERY_SERVER_PORT
# @brief The UDP port used for discovering the Server service.
DISCOVERY_SERVER_PORT = 5003