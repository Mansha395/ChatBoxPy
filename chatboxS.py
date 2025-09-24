import socket
import threading
import sys

class ChatServer:
    def __init__(self, IP, port):
        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server.bind((IP, port))
        self.server.listen(100)
        self.clients = {}  # {conn: username}
        self.message_history = []

    def handle_client(self, conn, addr):
        username = f"{addr[0]}:{addr[1]}"
        self.clients[conn] = username
        conn.send("Welcome to the chatroom!\nType /setname <name> to set your username.".encode())

        while True:
            try:
                msg = conn.recv(2048).decode()
                if not msg:
                    break

                if msg.startswith("/setname "):
                    new_name = msg.split(" ", 1)[1].strip()
                    self.clients[conn] = new_name
                    conn.send(f"Username changed to {new_name}".encode())

                elif msg.startswith("/search "):
                    keyword = msg.split(" ", 1)[1].lower()
                    results = [m for m in self.message_history if keyword in m.lower()]
                    if results:
                        conn.send("\n".join(results).encode())
                    else:
                        conn.send("No results found.".encode())

                elif msg.strip() == "/who":
                    user_list = "\n".join(self.clients.values())
                    conn.send(f"Connected users:\n{user_list}".encode())

                else:
                    full_msg = f"<{self.clients[conn]}> {msg}"
                    self.message_history.append(full_msg)
                    self.broadcast(full_msg, conn)

            except:
                break

        print(f"{self.clients[conn]} disconnected.")
        self.clients.pop(conn)
        conn.close()

    def broadcast(self, message, sender_conn=None):
        for client in self.clients:
            if client != sender_conn:
                try:
                    client.send(message.encode())
                except:
                    client.close()

    def send_to_user(self, username, message):
        for conn, name in self.clients.items():
            if name == username:
                try:
                    conn.send(f"<server to {username}> {message}".encode())
                    print(f"Sent to {username}")
                    return
                except:
                    print(f"Failed to send to {username}")
                    return
        print(f"User {username} not found.")

    def server_input(self):
        while True:
            command = input("Server> ")
            if command.startswith("@"):
                try:
                    name, msg = command[1:].split(" ", 1)
                    self.send_to_user(name, msg)
                except ValueError:
                    print("Usage: @username message")
            else:
                self.broadcast(f"<server> {command}")

    def start(self):
        threading.Thread(target=self.server_input, daemon=True).start()
        print("Server started. Waiting for connections...")
        while True:
            conn, addr = self.server.accept()
            print(f"{addr[0]} connected.")
            threading.Thread(target=self.handle_client, args=(conn, addr), daemon=True).start()

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python chat_server.py <IP> <PORT>")
        sys.exit()

    IP = sys.argv[1]
    Port = int(sys.argv[2])

    chat_server = ChatServer(IP, Port)
    chat_server.start()
