import socket

HOST = '0.0.0.0'
PORT = 65432

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.bind((HOST, PORT))
    s.listen()
    print(f"Server listens on port: {PORT}")

    conn, addr = s.accept()
    with conn:
        print(f"Connection established with address: {addr}")
        while True:
            data = conn.recv(1024)
            if not data:
                break
            
            received_text = data.decode('utf-8')
            print(f"Received message: {received_text}")

            reply = "Message received!".encode('utf-8')
            conn.sendall(reply)