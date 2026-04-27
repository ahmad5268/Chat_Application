'''
This module defines the behaviour of a client in your Chat Application
'''
import sys
import socket
from threading import Thread
from dataclasses import dataclass
import argparse
import time
import util

@dataclass
class Client:
    '''
    This is the main Client Class.
    Write your code inside this class.
    In the start() function, you will read user-input and act accordingly.
    receive_handler() function is running another thread and you have to listen
    for incoming messages in this function.
    '''
    name: str
    server_addr: str
    server_port: int
    sock: socket.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    running: bool = True
    receiver_started: bool = False
    def __post_init__(self):
        self.sock.settimeout(None)

    def start(self):
        '''
        Main Loop is here
        Start by sending the server a JOIN message.
        Waits for userinput and then process it
        '''
        try:
            self.sock.connect((self.server_addr, self.server_port))
        except Exception:
            return

        # Start receiver thread BEFORE sending join to avoid race condition
        if not self.receiver_started:
            self.receiver_started = True
            t = Thread(target=self.receive_handler)
            t.daemon = True
            t.start()

        # Send join message
        try:
            join_msg = util.make_message("join", 1, self.name)
            if join_msg == "":
                join_msg = f"join {self.name}"
            self.sock.send(join_msg.encode())
        except Exception:
            self.running = False
            return

        # Process user input
        for line in sys.stdin:
            if not self.running:
                break

            line = line.strip()
            if not line:
                continue

            parts = line.split()
            cmd = parts[0].lower()

            # Check for valid commands
            if cmd not in ["quit", "list", "msg", "file"]:
                print("incorrect user input format")
                continue

            if cmd == "quit":
                try:
                    disc_msg = util.make_message("disconnect", 2)
                    if disc_msg == "":
                        disc_msg = "disconnect"
                    self.sock.send(disc_msg.encode())
                except Exception:
                    pass
                self.running = False
                break

            if cmd == "list":
                try:
                    list_msg = util.make_message("list", 2)
                    if list_msg == "":
                        list_msg = "list"
                    self.sock.send(list_msg.encode())
                except Exception:
                    self.running = False
                    break

            if cmd == "file":
                try:
                    if len(parts) < 3:
                        print("incorrect user input format")
                        continue

                    count = int(parts[1])
                    recips = parts[2:2 + count]
                    fname = parts[2 + count]

                    # Read file content
                    try:
                        with open(fname, "r", encoding="utf-8") as f:
                            content = f.read()
                    except Exception:
                        continue

                    recip_str = " ".join(recips)
                    file_msg = f"file {count} {recip_str} {fname} {content}"
                    self.sock.send(file_msg.encode())
                except Exception:
                    continue

            # msg command
            if cmd == "msg":
                try:
                    self.sock.send(line.encode())
                except Exception:
                    self.running = False
                    break

        # Wait for any pending messages to be received
        time.sleep(0.5)  # Give receiver thread time to process pending messages

        try:
            self.sock.close()
        except Exception:
            pass

        print("quitting")

        #raise NotImplementedError

    def receive_handler(self):
        '''
        Waits for a message from server and process it accordingly
        '''
        while self.running:
            try:
                data = self.sock.recv(4096)
                if not data:
                    break

                parts = data.decode().strip().split()
                if not parts:
                    continue

                t = parts[0]

                if t == "response_users_list":
                    if len(parts) >= 3:
                        users = parts[2:]
                        users.sort()
                        print(f"list: {' '.join(users)}")
                    else:
                        print("list: ")

                elif t == "msg" and len(parts) >= 3:
                    sender = parts[1]
                    content = " ".join(parts[2:])
                    print(f"msg: {sender}: {content}")

                elif t == "file" and len(parts) >= 3:
                    sender = parts[1]
                    fname = parts[2]
                    content = " ".join(parts[3:]) if len(parts) > 3 else ""
                    print(f"file: {sender}: {fname}")
                    try:
                        with open(f"{self.name}_{fname}", "w", encoding="utf-8") as f:
                            f.write(content)
                    except Exception:
                        pass

                elif t == "err_server_full":
                    print("disconnected: server full")
                    self.running = False
                    break

                elif t == "err_username_unavailable":
                    print("disconnected: username not available")
                    self.running = False
                    break

            except Exception:
                break

        #raise NotImplementedError


# Do not change this part of code
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Chat Application Client")
    parser.add_argument(
        "-u", "--user",
        required=True,
        type=str,
        help="The username of the Client"
    )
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
    USER_NAME = args.user
    PORT = args.port
    DEST = args.address

    S = Client(USER_NAME, DEST, PORT)
    try:
        # Start receiving Messages
        T = Thread(target=S.receive_handler)
        T.daemon = True
        T.start()
        # Start Client
        S.start()
    except (KeyboardInterrupt, SystemExit):
        print("Exception occurred. Exiting...")
        sys.exit()
