import socket

HOST = '192.168.186.128'
PORT = 65432

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    print(f"Try connection {HOST}:{PORT}")
    s.connect((HOST, PORT))
    print("Connected")

    message = "Hello world!".encode('utf-8')
    s.sendall(message)
    print("Message sent")

    data = s.recv(1024)
    print(f"Retrun message: {data.decode('utf-8')}")