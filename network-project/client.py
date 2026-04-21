import socket
import os
from datetime import datetime

HOST = '127.0.0.1'
PORT = 60000


# Keep the output timestamps consistent and easy to scan.
def timestamp():
    return datetime.now().strftime("%H:%M:%S")


# A small banner makes each section of the client easier to spot.
def banner(title):
    line = "=" * 50
    print(f"\n{line}")
    print(title.center(50))
    print(line)


# This is our shared format for status messages.
def log(level, message):
    print(f"[{timestamp()}] [{level}] {message}")


# Prompt input with the same friendly timestamp style.
def prompt(message):
    return input(f"[{timestamp()}] {message}")

# Create the client socket and connect once at startup.
client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((HOST, PORT))
banner("CLIENT SESSION")
log("OK", f"Connected to {HOST}:{PORT}")

# Keep showing the menu until the user chooses to quit.
while True:
    banner("MAIN MENU")
    print("1. Send Message")
    print("2. Request File")
    print("3. Quit")

    choice = prompt("Choose an option: ")

    if choice == "1":
        # Tell the server we are about to send a normal text message.
        client.send("MSG".encode())

        log("INFO", "Ready to send a message to the server.")
        message = prompt("Type your message: ")
        client.send(message.encode())

        reply = client.recv(1024).decode()
        log("SERVER", reply)

    elif choice == "2":
        # Ask the server for a file by name.
        client.send("FILE".encode())

        log("INFO", "Starting file request.")
        filename = prompt("Enter the filename to request: ")
        client.send(filename.encode())

        status = client.recv(1024).decode()

        if status == "FOUND":
            log("INFO", "File found on server. Receiving data...")

            data = client.recv(4096)

            # Create the download folder the first time we need it.
            if not os.path.exists("received_files"):
                os.makedirs("received_files")

            save_path = os.path.join("received_files", f"received_{filename}")

            # Save the received file locally with a clear name.
            with open(save_path, 'wb') as f:
                f.write(data)

            log("OK", f"Transfer complete. Saved to {save_path}")

        else:
            log("ERROR", "The requested file was not found on the server.")

    elif choice == "3":
        # Let the server know this session is ending cleanly.
        client.send("QUIT".encode())
        log("INFO", "Disconnected from server.")
        break

    else:
        log("WARN", "Invalid menu option. Please choose 1, 2, or 3.")

# Close the socket after leaving the menu loop.
client.close()