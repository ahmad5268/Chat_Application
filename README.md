# Multi-client chat over TCP

A chat server and command-line client built directly on Python sockets. Users can message each other, share files and see who is online. It uses only the standard library.

## Features

- Up to 10 clients at once, with one server thread per connection
- Messages and files sent to one or several named users
- Rejects a taken username or a client over the limit, and handles unknown recipients
- A separate receiver thread in the client, so incoming messages arrive while you type

```mermaid
flowchart LR
    A[Client A] <-->|TCP| S[Chat server]
    B[Client B] <-->|TCP| S
    C[Client C] <-->|TCP| S
```

## Run it

Needs Python 3.10 or newer. Run from the `Code` directory, with the server and each client in its own terminal:

```bash
git clone https://github.com/ahmad5268/Chat_Application.git
cd Chat_Application/Code
python3 server.py            # terminal 1
python3 client.py -u alice   # terminal 2
python3 client.py -u bob     # terminal 3
```

| Command | Effect |
|---|---|
| `list` | Show who is online |
| `msg <count> <user> ... <text>` | Send a message to one or more users |
| `file <count> <user> ... <filename>` | Send a file to one or more users |
| `quit` | Disconnect |

## Tests

```bash
cd Code
python3 TestChatApp.py
```

The suite covers a single client, multiple clients, file sharing and error handling. All four pass.

## Related

[Reliable transport over UDP](https://github.com/ahmad5268/Reliable_Transport_Protocol_Implementation) runs the same kind of chat over a protocol I implemented on UDP instead of TCP.

## Context

This was a computer networks assignment at LUMS (CS 382). The course provided the skeleton, message utilities and test suite; the client and server logic is mine. If you are taking the course, please write your own.
