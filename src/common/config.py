## @package config
# @brief Configuration constants for the TTP and Server applications.
#
# This module contains the static IP addresses, port numbers,
# and buffer size used for network communication between 
# the TTP, Server, and Client.

## @var TTP_HOST
#  @brief the IP address of the TTP virtual machine.
TTP_HOST = "192.168.209.129"
## @var TTP_PORT
#  @brief The port number on which the TTP server listens for incoming connections.
TTP_PORT = 5000

## @var SERVER_HOST
SERVER_HOST = "192.168.209.128"
## @var SERVER_PORT
## @brief The port number on which the Hospital Server listens for connections.
SERVER_PORT = 5001

## @var BUFFER_SIZE
# @brief The size of the buffer used for receiving data over the network.
BUFFER_SIZE = 4096