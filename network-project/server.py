import socket
import os
from datetime import datetime

HOST = '127.0.0.1'
PORT = 60000


# Keep timestamps uniform across all server logs.
def timestamp():
    return datetime.now().strftime("%H:%M:%S")


# This banner separates major moments in the server output.
def banner(title):
    line = "=" * 50
    print(f"\n{line}")
    print(title.center(50))
    print(line)


# Use one logging style so the console stays easy to follow.
def log(level, message):
    print(f"[{timestamp()}] [{level}] {message}")

# Set up a basic TCP server that listens for one client at a time.
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen(1)

banner("SERVER CONSOLE")
log("OK", f"Listening on {HOST}:{PORT}")
log("INFO", "Waiting for client connection...")

# Pause here until a client connects.
conn, addr = server.accept()
log("OK", f"Client connected from {addr[0]}:{addr[1]}")

# Keep handling commands from the connected client.
while True:
    command = conn.recv(1024).decode()

    if not command:
        break

    if command == "MSG":
        # Read a text message from the client and send back a simple reply.
        message = conn.recv(1024).decode()
        log("CLIENT", f"Message received: {message}")

        reply = "Message received!"
        conn.send(reply.encode())
        log("INFO", "Acknowledgement sent to client.")

    elif command == "FILE":
        # Read the requested filename, then send the file if it exists.
        filename = conn.recv(1024).decode()
        log("CLIENT", f"Requested file: {filename}")

        if os.path.exists(filename):
            conn.send("FOUND".encode())

            # Read the file as raw bytes so any file type can be sent.
            with open(filename, 'rb') as f:
                data = f.read()
                conn.sendall(data)

            log("OK", f"File transfer completed: {filename}")

        else:
            conn.send("NOTFOUND".encode())
            log("ERROR", f"File not found: {filename}")

    elif command == "QUIT":
        # Stop the loop when the client wants to disconnect.
        log("INFO", "Client disconnected.")
        break

# Close both sockets before shutting the server down.
conn.close()
server.close()
log("INFO", "Server socket closed.")