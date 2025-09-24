import socket
import threading
import sys

def receive_messages(sock):
    while True:
        try:
            msg = sock.recv(2048).decode()
            if msg:
                print(f"\n{msg}\n> ", end="")
            else:
                break
        except:
            break

if len(sys.argv) != 3:
    print("Usage: python chat_client.py <IP> <PORT>")
    sys.exit()

IP = sys.argv[1]
Port = int(sys.argv[2])

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((IP, Port))

threading.Thread(target=receive_messages, args=(client,), daemon=True).start()

print("\n--------------------------")
print("Commands:")
print("/setname <name>  - Change your username")
print("/search <word>   - Search previous messages")
print("/who             - Show connected users")
print("Type any message to chat")
print("--------------------------")

while True:
    try:
        msg = input("> ")
        if msg:
            client.send(msg.encode())
    except KeyboardInterrupt:
        print("\nDisconnected.")
        client.close()
        break
