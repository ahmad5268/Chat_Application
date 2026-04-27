'''
This module defines the behaviour of server in your Chat Application
'''
import sys
import socket
from dataclasses import dataclass
import argparse
import util
from threading  import  Thread

@dataclass
class Server:
    '''
    This is the main Server Class. You will to write Server code inside this class.
    '''
    server_addr: str
    server_port: int
    sock: socket.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    clients: dict = None
    def __post_init__(self):
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEPORT, 1)
        except AttributeError:
            pass  # Not available on all systems
        self.sock.settimeout(None)
        self.sock.bind((self.server_addr, self.server_port))
        self.clients = {}

    def handle_client(self, conn, addr):
        '''
        Handle a single client connection from join to disconnect.
        Each client runs in its own thread.
        addr contains (ip_address, port) of the connecting client
        '''
        username = None
        is_connected = False

        try:
            # Get join message
            data = conn.recv(4096)
            if not data:
                conn.close()
                return

            parts = data.decode().strip().split()
            if len(parts) != 2 or parts[0] != "join":
                conn.close()
                return

            username = parts[1]

            # Try to add client atomically
            success, error = util.try_add_client(
                self.clients, username, conn, util.MAX_NUM_CLIENTS
            )
            if not success:
                error_display = util.send_error_to_client(conn, error, util.make_message)
                print(f"disconnected: {error_display}", flush=True)
                conn.close()
                return

            is_connected = True
            print(f"join: {username}", flush=True)

            # Handle messages
            while True:
                data = conn.recv(4096)
                if not data:
                    break

                msg = data.decode().strip()
                parts = msg.split()
                if not parts:
                    continue

                cmd = parts[0]

                if cmd == "list":
                    print(f"request_users_list: {username}", flush=True)
                    # Create snapshot to avoid holding reference during slow send
                    current_users = list(self.clients.keys())
                    users = sorted(current_users)
                    count = len(users)
                    if count > 0:
                        resp = f"response_users_list {count} {' '.join(users)}"
                    else:
                        resp = "response_users_list 0"
                    try:
                        conn.send(resp.encode())
                    except Exception:
                        break

                elif cmd == "disconnect":
                    break

                elif cmd == "msg":
                    if len(parts) < 3:
                        continue

                    try:
                        count = int(parts[1])
                        recipients = parts[2:2 + count]
                        text = " ".join(parts[2 + count:])
                    except (ValueError, IndexError):
                        continue

                    print(f"msg: {username}", flush=True)

                    # Get snapshot of clients for thread-safe iteration
                    clients_snapshot = util.get_clients_snapshot(self.clients)
                    seen = set()
                    for recipient in recipients:
                        if recipient in seen:
                            continue
                        seen.add(recipient)
                        if recipient in clients_snapshot:
                            try:
                                clients_snapshot[recipient].send(f"msg {username} {text}".encode())
                            except Exception:
                                pass
                        else:
                            print(f"msg: {username} to non-existent user {recipient}", flush=True)

                elif cmd == "file":
                    if len(parts) < 3:
                        continue

                    try:
                        count = int(parts[1])
                        recipients = parts[2:2 + count]
                        fname = parts[2 + count] if len(parts) > 2 + count else "unknown"
                        content = " ".join(parts[3 + count:]) if len(parts) > 3 + count else ""
                    except (ValueError, IndexError):
                        continue

                    print(f"file: {username}", flush=True)

                    # Get snapshot of clients for thread-safe iteration
                    clients_snapshot = util.get_clients_snapshot(self.clients)
                    seen = set()
                    for recipient in recipients:
                        if recipient in seen:
                            continue
                        seen.add(recipient)
                        if recipient in clients_snapshot:
                            try:
                                clients_snapshot[recipient].send(f"file {username} {fname} {content}".encode())
                            except Exception:
                                pass
                        else:
                            print(f"file: {username} to non-existent user {recipient}", flush=True)

        except Exception:
            pass
        finally:
            # Remove client if they were connected
            if util.remove_client_if_connected(self.clients, username, is_connected):
                print(f"disconnected: {username}", flush=True)
            try:
                conn.close()
            except Exception:
                pass



    def start(self):
        '''
        Main loop.
        continue receiving messages from Clients and processing it
        '''
        self.sock.listen(util.MAX_NUM_CLIENTS)

        while True:
            try:
                conn, addr = self.sock.accept()
                t = Thread(target=self.handle_client, args=(conn, addr))
                t.daemon = True
                t.start()
            except Exception:
                break
        #raise NotImplementedError


# Do not change this part of code
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Chat Application Server")
    parser.add_argument(
        "-p", "--port",
        type=int,
        default=15000,
        help="The server port, defaults to 15000"
    )
    parser.add_argument(
        "-a", "--address",
        type=str,
        default="localhost",
        help="The server IP or hostname, defaults to localhost"
    )

    args = parser.parse_args()
    PORT = args.port
    DEST = args.address

    SERVER = Server(DEST, PORT)
    try:
        SERVER.start()
    except (KeyboardInterrupt, SystemExit):
        print("Exception occurred. Exiting...")
        sys.exit()
