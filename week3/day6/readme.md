# Week 3 - Day 6: Networking Fundamentals

This lesson explains how a web connection works from opening a URL to exchanging data through network sockets.

## 1. Flow Control

**Flow control** prevents a fast sender from overwhelming a slow receiver. TCP uses the **receiver window**, or `rwnd`, to advertise the amount of data the receiver can currently accept.

For example, a client with 10 KB of free receiving-buffer space can advertise a 10 KB receiver window. The sender must not keep more data in flight than the advertised window allows. As the client processes received data, it frees buffer space and can advertise a larger window.

When the receiving buffer is full, the receiver may advertise a zero window:

```text
Receiver window = 0
```

The sender temporarily stops sending normal application data until the receiver reports available buffer space.

**Example:**

A video application is receiving data faster than a user interface can render each frame. TCP flow control slows the sender or pauses further transmission so frames do not accumulate beyond the receiver's capacity.

**English interview explanation:**

> Flow control protects the receiver. TCP uses the receiver window, `rwnd`, to tell the sender how much receive-buffer capacity is available.

## 2. Congestion Control and Slow Start

**Congestion control** prevents a sender from placing too much traffic on a congested network.

| Mechanism | Protects | Control value |
|---|---|---|
| Flow control | Receiver | `rwnd` |
| Congestion control | Network | `cwnd` |

`rwnd` is advertised by the receiver, while `cwnd` is the sender's estimate of how much data the network can carry. The sender's effective limit is approximately:

```text
Sending limit = minimum(rwnd, cwnd)
```

For example, if `rwnd` is 100 KB and `cwnd` is 20 KB, the sender can have only about 20 KB of unacknowledged data in flight.

### Slow Start

When a TCP connection starts, the sender does not initially know the network's capacity. **Slow Start** begins with a small congestion window and increases `cwnd` as acknowledgments arrive.

In a simplified model, the window can grow as follows:

```text
1 MSS -> 2 MSS -> 4 MSS -> 8 MSS -> 16 MSS
```

This is exponential growth, although real implementations may differ because of initial-window settings and acknowledgment behavior.

Packet loss can indicate congestion. TCP then reduces its sending window and may retransmit missing packets. TCP congestion control commonly includes Slow Start, Congestion Avoidance, Fast Retransmit and Fast Recovery.

**Example:**

A warehouse represents the receiver, while a highway represents the network. Flow control determines whether the warehouse has storage space. Congestion control determines whether the highway can handle the traffic.

**English interview explanation:**

> Congestion control protects the network from overload. TCP maintains a congestion window, `cwnd`, and roughly doubles it during Slow Start when acknowledgments arrive. Packet loss or congestion signals may cause the sender to reduce its rate.

## 3. DNS

**DNS, or Domain Name System**, translates human-readable domain names into IP addresses.

For example:

```text
Domain: www.example.com
IPv4:   93.184.216.34
```

Humans can remember names more easily, while network communication uses IP addresses.

### DNS Lookup Flow

1. The browser checks its DNS cache.
2. If necessary, it queries a recursive DNS resolver.
3. The resolver queries a root DNS server to locate the appropriate top-level domain server.
4. The top-level-domain server identifies the domain's authoritative nameserver.
5. The authoritative nameserver returns the requested DNS record.
6. The resolver caches the answer and returns it to the browser.

Common DNS records include:

| Record | Purpose |
|---|---|
| `A` | Maps a domain to an IPv4 address |
| `AAAA` | Maps a domain to an IPv6 address |
| `CNAME` | Creates an alias to another domain |
| `MX` | Identifies a mail server |
| `NS` | Identifies an authoritative nameserver |
| `TXT` | Stores text, commonly for verification or security |

In Windows, DNS lookup can be tested with:

```powershell
nslookup google.com
```

**Example:**

When a browser needs `github.com`, DNS resolves the domain to one or more IP addresses. DNS does not establish the network connection; TCP or QUIC establishes the transport connection after the IP address is known.

**English interview explanation:**

> DNS translates domain names into IP addresses. A resolver may use cached answers or query root, top-level-domain and authoritative servers to obtain a record.

## 4. HTTP/1.1, HTTP/2 and HTTP/3

**HTTP (Hypertext Transfer Protocol)** is an application-layer protocol for client-server communication.

Example HTTP request:

```http
GET /products HTTP/1.1
Host: example.com
Accept: application/json
```

Example response:

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"product": "Laptop"}
```

Common status codes include:

| Code | Meaning |
|---|---|
| `200` | OK |
| `301` | Moved Permanently |
| `400` | Bad Request |
| `401` | Unauthorized |
| `404` | Not Found |
| `500` | Internal Server Error |

### HTTP/1.1

HTTP/1.1 can reuse a persistent TCP connection for multiple requests, but browsers often opened several connections to achieve parallelism. It can also experience response-level Head-of-Line (HOL) blocking.

### HTTP/2

HTTP/2 uses **multiplexing** to send frames belonging to multiple streams over one TCP connection.

For example, one browser connection can simultaneously carry streams for HTML, CSS and JavaScript. HTTP/2 also uses binary framing and header compression through HPACK.

HTTP/2 reduces application-level blocking, but packet loss in the underlying TCP connection can still block delivery of the connection's streams.

### HTTP/3

HTTP/3 runs over **QUIC**, which is built on UDP. QUIC provides reliability, encryption and independent streams.

Protocol stacks are commonly represented as:

```text
HTTP/1.1: HTTP -> TCP -> IP
HTTP/2:   HTTP/2 -> TCP + TLS -> IP
HTTP/3:   HTTP/3 -> QUIC + TLS 1.3 -> UDP -> IP
```

| Feature | HTTP/1.1 | HTTP/2 | HTTP/3 |
|---|---|---|---|
| Transport | TCP | TCP | QUIC/UDP |
| Multiplexing | Limited | Yes | Yes |
| Header compression | Basic | HPACK | QPACK |
| TCP-level HOL blocking | Yes | Yes | No TCP transport |

**English interview explanation:**

> HTTP/1.1 is based mainly on persistent TCP connections, HTTP/2 adds multiplexed streams over one TCP connection, and HTTP/3 uses QUIC over UDP for independent streams and more efficient recovery from packet loss.

## 5. TLS and HTTPS

**HTTPS** is HTTP protected by **TLS (Transport Layer Security)**. TLS provides:

- **Confidentiality:** Outsiders cannot read the transmitted data.
- **Integrity:** The client and server can detect modifications.
- **Authentication:** The client verifies that it is communicating with the expected server.

### Public and Private Keys

A server has a public/private key pair:

- The **public key** is shared through a digital certificate.
- The **private key** remains secret on the server.

A Certificate Authority (CA) signs the server certificate. A browser verifies the certificate's trusted CA chain, domain name and validity period.

### Simplified TLS 1.3 Handshake

1. The client sends `ClientHello`, including supported TLS versions and cryptographic options.
2. The server selects parameters and sends `ServerHello` with a key share.
3. The client and server perform a key exchange and derive shared traffic keys.
4. The server provides its certificate.
5. The client validates the certificate.
6. Both sides exchange and validate `Finished` messages.
7. Secure application data starts flowing.

TLS uses **asymmetric cryptography** for authentication and key exchange. It generally uses **symmetric cryptography** for efficient encryption of application data.

**Example:**

Without TLS, a login body could expose:

```text
username=arjun&password=secret
```

With TLS, this information is transmitted inside encrypted application data.

**English interview explanation:**

> TLS provides encrypted, integrity-protected and authenticated communication. In TLS 1.3, the client and server negotiate parameters, perform key exchange and verify the server certificate. They then derive symmetric traffic keys for application data.

## 6. Socket Programming

A **socket** is a communication endpoint used by processes to exchange bytes over a network.

Python creates a TCP socket with:

```python
import socket

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
```

### Server-Side Operations

#### `socket()`

Creates a socket:

```python
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
```

#### `bind()`

Associates the socket with an IP address and port:

```python
server.bind(("127.0.0.1", 5000))
```

#### `listen()`

Marks the socket as listening for incoming connections:

```python
server.listen()
```

`listen()` does not accept a client; it prepares the socket to accept connections.

#### `accept()`

Waits for and accepts a client connection:

```python
connection, client_address = server.accept()
```

`server` is the listening socket. `connection` is a new socket used to communicate with that specific client.

### Client-Side Operations

#### `connect()`

The client connects to the server:

```python
client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect(("127.0.0.1", 5000))
```

#### `sendall()`

The client or server sends all of the supplied bytes:

```python
client.sendall(b"Hello from Client")
```

#### `recv()`

Receives available bytes:

```python
data = connection.recv(1024)
print(data.decode())
```

The returned data can be smaller than the requested number of bytes.

#### `close()`

Closes a connected socket:

```python
connection.close()
server.close()
```

### Complete TCP Example

**Server:**

```python
import socket

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(("127.0.0.1", 5000))
server.listen()

print("Server waiting for a client...")
connection, address = server.accept()
print("Connected:", address)

data = connection.recv(1024)
print("Client:", data.decode())

connection.sendall(b"Hello from Server")
connection.close()
server.close()
```

**Client:**

```python
import socket

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect(("127.0.0.1", 5000))
client.sendall(b"Hello from Client")

response = client.recv(1024)
print("Server:", response.decode())

client.close()
```

Run the server first in one terminal and the client in another terminal.

### TCP Is a Byte Stream

TCP does not automatically preserve application message boundaries:

```python
client.sendall(b"HELLO")
client.sendall(b"WORLD")
```

The receiver might receive `HELLOWORLD` in one `recv()` call or receive the bytes in several chunks.

Applications therefore need **message framing**. One common framing method uses newline delimiters:

```text
PING\n
ECHO Hello\n
QUIT\n
```

The receiver reads until `\n`, then processes one complete command.

**English interview explanation:**

> A socket is a communication endpoint. A TCP server creates a socket, binds it to an address and port, listens and accepts a client. The client creates a socket and connects. Both sides use `sendall()` and `recv()` to exchange bytes and then close their sockets. TCP is a byte stream, so applications often need framing to define message boundaries.

## 7. Complete Web-Opening Flow

Opening `https://www.example.com` involves:

1. The browser performs a DNS lookup.
2. DNS returns an IP address.
3. The browser establishes TCP or QUIC transport.
4. TLS creates a secure connection for HTTPS.
5. The browser sends an HTTP request.
6. The server processes the request and sends an HTTP response.
7. The browser renders the returned HTML, CSS, JavaScript and media.

Example HTTP request:

```http
GET /products HTTP/1.1
Host: www.example.com
```

Example HTTP response:

```http
HTTP/1.1 200 OK
Content-Type: text/html
```

The response body contains the resource requested by the browser.

## Quick Revision

| Concept | Purpose | Important term |
|---|---|---|
| Flow control | Prevents receiver overload | `rwnd` |
| Congestion control | Prevents network overload | `cwnd` |
| Slow Start | Gradually discovers network capacity | Exponential growth |
| DNS | Converts a domain name to an IP address | Resolver, A, AAAA |
| HTTP/1.1 | Request-response over persistent TCP | Persistent connection |
| HTTP/2 | Multiplexes streams over one TCP connection | HPACK |
| HTTP/3 | Uses QUIC over UDP | Independent streams |
| TLS | Encrypts, authenticates and protects integrity | TLS 1.3 |
| Socket | Network communication endpoint | `bind`, `listen`, `accept`, `connect` |
