# SCS - Emulating environment with TTP and Client-Server data exchange

## Overview
This project aims to design and develop a set of three independent applications to emulate a secure communication environment involving a User (Client), a Server, and a Trusted Third Party (TTP). 

The system implements a **real-life medical scenario**:
- **User (Doctor):** A medical professional requesting access to sensitive patient records.
- **Server (Hospital Database):** A secure server hosting electronic health records (EHR).
- **TTP (National Health Identity Provider):** A centralized authority that authenticates both doctors and hospital servers.

## System Architecture
The environment is distributed across a virtual network to emulate real-world conditions:

- **VM 1 (Server):** Handles service requests and data transfer.
- **VM 2 (TTP):** Manages registration, RSA public key certificates, and session key generation.
- **Physical PC (User):** Client application with a GUI for the doctor to interact with the system.

## Project Structure
- `/src/client`: Doctor's application (GUI).
- `/src/server`: Hospital database application.
- `/scr/ttp`: Identity provider application.
- `/logs`: Secure logs with timestamps for Server and TTP activities
- `/docs`: Technical documentation and Doxygen-generated issued by the TTP.
- `/tests`: Scripts for validating functionality and simulating security threats.
