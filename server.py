import socket
import threading

HOST = '127.0.0.1'      # use '0.0.0.0' to accept clients from other machines
PORT = 1234
LISTENER_LIMIT = 5

# Protocol (every message is one line ending in "\n"):
#   client -> server : first line = username, then one line per chat message
#   server -> client : "OK" or "ERR:reason"      (reply to the username)
#                      "MSG:alice: hello"        (chat message)
#                      "SYS:alice joined ..."    (join/leave notices)
#                      "USERS:alice,bob"         (current online list)

clients = {}                 # username -> socket
clients_lock = threading.Lock()


def send_line(sock, line):
    sock.sendall((line + "\n").encode("utf-8"))


def broadcast(line):
    with clients_lock:
        targets = list(clients.values())
    for sock in targets:
        try:
            send_line(sock, line)
        except OSError:
            # Dead socket: closing it makes its handler thread clean up.
            try:
                sock.close()
            except OSError:
                pass


def broadcast_users():
    with clients_lock:
        names = ",".join(clients.keys())
    broadcast(f"USERS:{names}")


def handle_client(sock):
    username = None
    reader = sock.makefile("r", encoding="utf-8", newline="\n")
    try:
        name = reader.readline().strip()

        if not name or "," in name or ":" in name:
            send_line(sock, "ERR:Invalid username (no commas or colons)")
            return

        with clients_lock:
            if name.lower() in (n.lower() for n in clients):
                taken = True
            else:
                taken = False
                clients[name] = sock
                username = name
            # Reply while holding the lock so "OK" always arrives
            # before any broadcast that includes this client.
            send_line(sock, "ERR:Username already taken" if taken else "OK")

        if taken:
            return

        print(f"{username} joined")
        broadcast(f"SYS:{username} joined the chat")
        broadcast_users()

        for line in reader:
            line = line.strip()
            if line:
                broadcast(f"MSG:{username}: {line}")

    except (OSError, UnicodeDecodeError):
        pass
    finally:
        if username:
            with clients_lock:
                clients.pop(username, None)
            print(f"{username} left")
            broadcast(f"SYS:{username} left the chat")
            broadcast_users()
        try:
            sock.close()
        except OSError:
            pass


def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        server.bind((HOST, PORT))
    except OSError as e:
        print(f"Unable to bind to {HOST}:{PORT}: {e}")
        return

    server.listen(LISTENER_LIMIT)
    print(f"Listening on {HOST}:{PORT}")

    while True:
        sock, address = server.accept()
        print(f"Connection from {address[0]}:{address[1]}")
        threading.Thread(target=handle_client, args=(sock,), daemon=True).start()


if __name__ == "__main__":
    main()
