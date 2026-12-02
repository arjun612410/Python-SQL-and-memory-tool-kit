# Week 3 - Day 7: TCP Protocol Design

This lesson covers the design and implementation concepts for a custom TCP client-server protocol.

## 1. Protocol Design

A **protocol** is a set of rules that defines how communicating systems exchange messages.

For example, HTTP defines rules for requests and responses:

```http
GET /users HTTP/1.1
Host: example.com
```

Our project uses a custom, text-based application protocol. The supported commands are:

```text
PING
ECHO Hello
QUIT
```

| Client command | Server response |
|---|---|
| `PING` | `PONG` |
| `ECHO Hello` | `Hello` |
| `QUIT` | `BYE` |
| Unknown command | `ERROR Unknown command` |

TCP transports bytes only. It does not understand `PING`, `PONG`, or `ECHO`; the application code defines the meaning of these commands.

**English interview explanation:**

> A protocol defines the message format and communication rules between two systems. This project implements an application-level TCP protocol with `PING`, `ECHO`, and `QUIT` commands.

## 2. PING and PONG

The application-level PING command differs from ICMP Ping.

- **ICMP Ping** tests whether a destination is reachable at the network level.
- **TCP PING** checks whether an already-connected application server is responsive.

Example exchange:

```text
Client: PING
Server: PONG
```

A PONG response confirms that the application received and processed the command. It does not prove that every internal component, such as the database or CPU, is healthy.

**English interview explanation:**

> PING is a health-check command sent over an established TCP connection. The server returns PONG to confirm that the application is responsive.

## 3. TCP Is a Byte Stream

TCP does not preserve application message boundaries. It provides a reliable, ordered stream of bytes.

Suppose a client sends two messages:

```python
client.sendall(b"PING")
client.sendall(b"ECHO Hello")
```

The server might receive them as:

```text
PINGECHO Hello
```

It might also receive the bytes in separate or uneven chunks:

```text
PIN
GECHO He
llo
```

TCP does not tell the application where one message ends and the next begins.

**English interview explanation:**

> TCP provides a reliable, ordered byte stream, but it does not preserve application message boundaries. The application must implement message framing.

## 4. Message Framing

**Message framing** lets the receiver determine where each complete message starts and ends.

### 4.1 Delimiter-Based Framing

A delimiter is added to the end of every message. This protocol uses newline (`\n`) framing:

```text
PING\n
ECHO Hello\n
QUIT\n
```

The receiver interprets a newline as the end of one command.

For example, even if TCP returns fragmented bytes:

```text
PIN
G\nECHO He
llo\nQUIT\n
```

The application can reconstruct:

```text
PING
ECHO Hello
QUIT
```

Newline framing is suitable for text-based, one-line commands.

### 4.2 Fixed-Length Framing

Every message has a known, fixed size. For example, each message might contain exactly 10 bytes:

```text
PING      |
HELLO     |
```

Padding may be required, making this technique inefficient for variable-length messages.

### 4.3 Length-Prefix Framing

The message length is sent before the message data:

```text
5:HELLO
4:PING
```

The receiver first reads the length and then reads that number of bytes. This is useful for binary protocols and variable-length messages.

| Framing method | Typical use case |
|---|---|
| Delimiter | Text commands and chat protocols |
| Fixed length | Fixed-size records |
| Length prefix | Binary or variable-length protocols |

This project uses newline delimiter framing.

## 5. Receive Buffer

When the receiver reads bytes, it must not discard partial messages. It stores incomplete data in a **receive buffer**.

Example input:

```text
b"PING\nECHO Hello\nQUI"
```

The receiver can extract:

```text
PING
ECHO Hello
```

It retains `QUI` until more bytes arrive. When `T\n` arrives, it combines the partial data and extracts `QUIT`.

Conceptual processing loop:

```python
buffer += incoming_data

while b"\n" in buffer:
    message, buffer = buffer.split(b"\n", 1)
    process(message)
```

- `buffer += incoming_data` combines new bytes with incomplete data.
- `b"\n" in buffer` checks whether a complete message exists.
- `buffer.split(b"\n", 1)` extracts only the first complete message.
- The `while` loop processes multiple messages that arrive in one read.

Each client connection should maintain a separate receive buffer. Buffers belonging to different clients must not be mixed.

**English interview explanation:**

> The server maintains a receive buffer, appends incoming TCP bytes, and extracts complete messages when a newline is found. Incomplete bytes remain in the buffer until the rest of the message arrives.

## 6. Command Parsing

After framing produces a complete message, a **command parser** separates it into a command and optional arguments.

```text
PING             -> command: PING, argument: none
ECHO Hello Bhai  -> command: ECHO, argument: Hello Bhai
QUIT             -> command: QUIT, argument: none
ABC              -> command: ABC, argument: none
```

Example:

```python
message = "ECHO Hello Bhai"
parts = message.split(" ", 1)

command = parts[0]
argument = parts[1] if len(parts) > 1 else ""

print(command)   # ECHO
print(argument)  # Hello Bhai
```

`split(" ", 1)` performs at most one split, preserving spaces and the complete argument.

The command handler processes the parsed command:

```python
if command == "PING":
    response = "PONG"
elif command == "ECHO":
    response = argument
elif command == "QUIT":
    response = "BYE"
else:
    response = "ERROR Unknown command"
```

The parser identifies what the client requested. The handler decides what action to perform.

**English interview explanation:**

> A command parser identifies the command and extracts its arguments. A command handler then executes the corresponding operation and creates the response.

## 7. QUIT Command

The `QUIT` command is special because it terminates the application-level session.

Example:

```text
Client: PING
Server: PONG

Client: ECHO Hello
Server: Hello

Client: QUIT
Server: BYE
```

After sending `BYE`, the server should close the TCP connection. Sending the response alone does not automatically close the socket.

The protocol should define that no commands are accepted after `QUIT`.

**English interview explanation:**

> The QUIT command ends the application session. The server sends BYE and then explicitly closes the client's TCP connection.

## 8. Handling Multiple Clients

A server can accept and manage many concurrent client connections. Every connection should have its own handler and receive buffer.

```text
Client 1 -> PING  -> PONG
Client 2 -> ECHO Hi -> Hi
Client 3 -> PING  -> PONG
```

An incomplete message from one client must remain separate from all other clients' data.

### 8.1 Thread-per-Client Architecture

A separate thread handles each accepted connection:

```python
thread = threading.Thread(
    target=handle_client,
    args=(connection, address)
)
thread.start()
```

```text
Client 1 -> Thread 1 -> Handler 1
Client 2 -> Thread 2 -> Handler 2
Client 3 -> Thread 3 -> Handler 3
```

While one thread waits for network data, the operating system can schedule other threads.

### 8.2 Asyncio Architecture

An asyncio server starts an asynchronous handler for each connection:

```python
asyncio.start_server(handle_client, host, port)
```

```text
Client 1 -> Coroutine 1
Client 2 -> Coroutine 2
Client 3 -> Coroutine 3
              Event Loop
```

When a coroutine waits for I/O, it suspends and allows the event loop to run other ready handlers.

| Feature | Thread-per-client | Asyncio |
|---|---|---|
| Unit of concurrency | Worker thread | Coroutine |
| Scheduler | Operating system | Event loop |
| Waiting for network I/O | Thread may block | Coroutine suspends |
| Memory and management overhead | Generally higher | Generally lower |
| Programming style | Synchronous functions | Async functions and `await` |

Asyncio is not automatically faster. The implementation and workload must be benchmarked.

**English interview explanation:**

> In a thread-per-client server, each connection uses a separate worker thread. In an asyncio server, client handlers are coroutines managed by an event loop, and they suspend instead of blocking while waiting for I/O.

## 9. Logging

**Logging** records application events for debugging, monitoring, and analysis.

Unlike `print()`, the Python `logging` module supports severity levels and configurable destinations such as files.

| Level | Meaning |
|---|---|
| `DEBUG` | Detailed diagnostic information |
| `INFO` | Normal application events |
| `WARNING` | Unexpected but recoverable situations |
| `ERROR` | A failed operation |
| `CRITICAL` | A serious failure |

Example:

```python
import logging

logging.basicConfig(
    filename="server.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logging.info("Server started")
logging.warning("Unknown command received")
logging.error("Connection failed")
```

Example log output:

```text
2026-12-02 20:10:00 | INFO | 127.0.0.1:63085 | PING | 2ms
2026-12-02 20:10:03 | INFO | 127.0.0.1:63085 | ECHO | 1ms
2026-12-02 20:10:06 | INFO | 127.0.0.1:63085 | QUIT | 1ms
```

The project log may record the timestamp, level, client address, command, and processing duration.

**English interview explanation:**

> Logging records important events such as connections, commands, disconnections, and errors. It is more suitable than print statements for debugging and monitoring an application.

## 10. Load Testing

**Load testing** evaluates how a server behaves when many clients connect and send requests simultaneously.

For example, the server can be tested with 50 clients:

```text
Client 1  ─┐
Client 2   │
...
Client 50 ─┴──> TCP Server
```

A load test should measure:

- Number of successful connections
- Number of successful responses
- Number of failed requests
- Total test time
- Average request latency

Illustrative result:

```text
Total clients: 50
Successful: 50
Failed: 0
Total time: 0.45 seconds
```

These values are only an example. Actual results should come from the benchmark.

## 11. Benchmarking Threaded and Async Servers

**Benchmarking** runs the same workload on different implementations and compares the measured results.

A fair benchmark should use:

- The same protocol and commands
- The same number of clients
- The same machine
- The same test duration or request count
- No server startup time included in request measurements

Example metrics:

| Metric | Threaded | Async |
|---|---|---|
| Clients | 50 | 50 |
| Successful requests | Measured | Measured |
| Failed requests | Measured | Measured |
| Total time | Measured | Measured |
| Average latency | Measured | Measured |

Important performance terms:

- **Latency** is the time taken to receive a response after sending a request.
- **Throughput** is the number of requests successfully processed per second.

For example:

```text
100 requests completed in 2 seconds
Throughput = 50 requests/second
```

The purpose is to understand trade-offs, not to assume that one architecture is always better.

**English interview explanation:**

> Load testing evaluates a server under many concurrent clients. Benchmarking compares implementations using metrics such as total time, average latency, throughput, and failed requests.

## Quick Revision

| Concept | Key point |
|---|---|
| Protocol | Defines application message rules and formats |
| PING/PONG | Confirms application responsiveness |
| TCP byte stream | TCP does not preserve message boundaries |
| Delimiter framing | A newline separates complete messages |
| Receive buffer | Stores incomplete TCP data |
| Command parser | Separates command and arguments |
| QUIT | Sends BYE and closes the connection |
| Thread-per-client | Uses one thread for each connection |
| Asyncio | Uses coroutines and an event loop |
| Logging | Records events with severity levels |
| Load testing | Measures server behavior under concurrency |
| Benchmarking | Compares performance under the same workload |
