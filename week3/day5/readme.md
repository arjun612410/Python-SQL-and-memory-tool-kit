# Week 3 - Day 5: Computer Networking Fundamentals

This guide explains the networking concepts covered in today's lesson:

1. Networking and protocols
2. The OSI model
3. The TCP/IP model
4. IP addresses and ports
5. TCP
6. UDP
7. TCP three-way handshake
8. TCP connection teardown
9. The client-server model
10. How a complete web request works

## 1. Networking and Protocols

**Networking** is the process of exchanging data between two or more computing devices.

For example:

- A laptop communicates with a website server.
- A mobile application communicates with a backend API.
- An application communicates with a database server.

A **protocol** is a set of predefined rules that defines how devices communicate and exchange data.

Common protocols include:

| Protocol | Purpose |
|---|---|
| HTTP | Transfers web resources |
| HTTPS | Transfers web resources securely |
| TCP | Provides reliable, ordered transport |
| UDP | Provides connectionless, low-overhead transport |
| DNS | Converts a domain name into an IP address |
| SMTP | Transfers email |

**Example:** When a browser sends an HTTP request to a server, both devices follow the same HTTP rules. The underlying transport is commonly TCP for HTTP/1.1 and HTTP/2.

**Interview answer:** A protocol is a standardized set of rules that determines how computers format, send, receive and interpret data.

## 2. OSI Model

The **Open Systems Interconnection (OSI) model** is a conceptual framework that divides network communication into seven layers. Each layer has a specific responsibility.

| Layer | Name | Responsibility |
|---|---|---|
| 7 | Application | Provides network services to applications |
| 6 | Presentation | Handles data formatting, encryption and compression |
| 5 | Session | Establishes, manages and terminates communication sessions |
| 4 | Transport | Provides application-to-application delivery |
| 3 | Network | Handles IP addressing and routing |
| 2 | Data Link | Delivers frames on a local network |
| 1 | Physical | Transmits raw bits over a physical medium |

### Layer 7: Application

The Application layer provides network protocols used by applications. Examples include HTTP, HTTPS, DNS and SMTP.

When a browser opens `https://example.com`, HTTP and HTTPS operate as application-layer protocols.

### Layer 6: Presentation

The Presentation layer represents data in formats that the communicating systems can understand. It is associated with encoding, encryption and compression.

For example, UTF-8 converts text characters into a byte representation. TLS encryption is commonly implemented through application and transport libraries rather than a dedicated OSI presentation implementation.

### Layer 5: Session

The Session layer conceptually establishes, manages and maintains communication sessions.

For example, a remote login or a long-running communication session may require session management. In modern implementations, many session responsibilities are handled by application frameworks or protocols.

### Layer 4: Transport

The Transport layer provides communication between application endpoints.

Its responsibilities include:

- Dividing data into segments or datagrams
- Identifying applications with port numbers
- Reassembling received data
- Flow control
- Reliability in TCP

For example, a browser and an SSH client on the same computer may receive network traffic through different transport ports.

### Layer 3: Network

The Network layer handles logical addressing and routing. It uses Internet Protocol (IP) addresses to forward packets across networks.

For example, packets sent from a laptop in Delhi to a server in Mumbai are routed based on their destination IP address.

### Layer 2: Data Link

The Data Link layer provides communication between devices on the same local network.

It uses frames and MAC addresses. A MAC address identifies a network interface locally.

For example:

```text
A4:5E:60:12:AB:CD
```

Ethernet and Wi-Fi operate at the Data Link and Physical layers.

### Layer 1: Physical

The Physical layer transmits raw bits using a physical medium, such as copper cables, fiber-optic cables or radio waves.

**Encapsulation:** As data moves down the OSI layers, lower layers add protocol headers or trailers. At the receiver, each layer removes its corresponding information. This reverse process is called **decapsulation**.

**Example:**

```text
Application data
→ TCP segment
→ IP packet
→ Ethernet frame
→ Bits
```

**Interview answer:** The OSI model is a seven-layer reference model that explains network communication from user-facing applications down to physical transmission.

## 3. TCP/IP Model

The **TCP/IP model** is a practical architecture used by the Internet. It has four layers:

| TCP/IP layer | OSI equivalent |
|---|---|
| Application | Application, Presentation and Session |
| Transport | Transport |
| Internet | Network |
| Network Access/Link | Data Link and Physical |

The TCP/IP layers are:

1. **Application:** HTTP, HTTPS, DNS, SMTP and FTP.
2. **Transport:** TCP and UDP.
3. **Internet:** IP addressing, routing and forwarding.
4. **Network Access/Link:** Ethernet, Wi-Fi and physical transmission.

**OSI vs. TCP/IP:**

- OSI is a seven-layer reference model.
- TCP/IP is a practical four-layer Internet architecture.
- OSI separates application-level concerns into three layers.
- TCP/IP combines them into one Application layer.
- OSI was developed as a conceptual standard.
- TCP/IP evolved around the protocols used on the Internet.

**Interview answer:** The TCP/IP model is a four-layer practical protocol architecture. Its Application, Transport, Internet and Network Access layers correspond broadly to the seven OSI layers.

## 4. IP Addresses and Ports

An **IP address** identifies a host or network interface and enables logical routing.

Example IPv4 address:

```text
192.168.1.10
```

### IPv4 and IPv6

| Version | Size | Example |
|---|---|---|
| IPv4 | 32 bits | `192.168.1.10` |
| IPv6 | 128 bits | `2001:db8::1` |

IPv4 has approximately 4.3 billion address combinations. IPv6 provides a vastly larger address space.

### Public and Private IP Addresses

A **private IP address** is used inside a local network. Common ranges include `10.x.x.x`, `172.16.x.x` to `172.31.x.x`, and `192.168.x.x`.

A **public IP address** is used for globally routable Internet communication.

For example, a laptop may use `192.168.1.10` on a home network, while its router communicates with the Internet using the router's public IP address. The router uses Network Address Translation (NAT) to manage this communication.

### Ports

An IP address identifies a host. A **port number** identifies a specific application or service endpoint on that host.

```text
127.0.0.1:8000
```

Here:

- `127.0.0.1` is the IP address.
- `8000` is the port number.

Common ports include:

| Port | Service |
|---|---|
| 22 | SSH |
| 25 | SMTP |
| 53 | DNS |
| 80 | HTTP |
| 443 | HTTPS |
| 5432 | PostgreSQL |
| 8000 | Common development server port |

IP address and port together identify a network endpoint. A useful analogy is that the IP address identifies a building and the port identifies a particular room.

**Interview answer:** An IP address identifies a host or network interface, while a port identifies a specific application endpoint on that host.

## 5. TCP

**TCP (Transmission Control Protocol)** is a connection-oriented transport protocol that provides reliable, ordered byte-stream delivery.

Its main properties are:

- **Connection-oriented:** The connection is established before application data transfer.
- **Reliable delivery:** TCP uses acknowledgments, sequence numbers and retransmission.
- **Ordered delivery:** TCP reassembles data in the correct byte order.
- **Flow control:** TCP limits transmission according to the receiver's capacity.
- **Congestion control:** TCP adjusts the sending rate when the network is congested.

For example, if a 500 MB file loses a packet during download, TCP detects the loss and retransmits the missing data.

TCP is commonly used by HTTP/1.1, HTTP/2, SSH, FTP and database connections.

**Interview answer:** TCP is a connection-oriented transport protocol that provides reliable and ordered byte-stream delivery using sequence numbers, acknowledgments, retransmissions, flow control and congestion control.

## 6. UDP

**UDP (User Datagram Protocol)** is a connectionless transport protocol. It sends independent datagrams without built-in delivery, ordering or retransmission guarantees.

UDP has lower protocol overhead and does not wait for acknowledgments.

| Feature | TCP | UDP |
|---|---|---|
| Connection | Connection-oriented | Connectionless |
| Reliability | Built-in retransmission | No built-in guarantee |
| Ordering | Ordered delivery | No built-in ordering |
| Data model | Byte stream | Datagrams |
| Overhead | Higher | Lower |

Common UDP use cases include DNS queries, live voice or video communication, online gaming and real-time media.

For a live video call, waiting to retransmit an old packet may be less useful than moving on to newer video data. However, UDP is not automatically faster in every situation; performance depends on the network, application and implementation.

**Interview answer:** UDP is a connectionless protocol that sends datagrams without built-in guarantees of delivery or ordering. It is suitable for latency-sensitive applications that can tolerate occasional packet loss.

## 7. TCP Three-Way Handshake

TCP establishes a connection using the **three-way handshake**:

1. The client sends **SYN**.
2. The server responds with **SYN-ACK**.
3. The client sends **ACK**.

```text
Client → Server: SYN
Server → Client: SYN-ACK
Client → Server: ACK
```

The handshake synchronizes initial sequence numbers and confirms that both directions of communication are reachable.

For example:

```text
Client SYN: sequence number 100
Server SYN-ACK: sequence number 500, acknowledgment 101
Client ACK: acknowledgment 501
```

After the final ACK, application data can begin transferring.

**Interview answer:** The TCP three-way handshake is SYN, SYN-ACK, ACK. It establishes a connection and synchronizes sequence numbers before data transfer begins.

## 8. TCP Connection Teardown

A graceful TCP connection closes in four main steps:

1. The client sends `FIN`.
2. The server sends `ACK`.
3. The server sends `FIN`.
4. The client sends `ACK`.

```text
Client → Server: FIN
Server → Client: ACK
Server → Client: FIN
Client → Server: ACK
```

Because TCP is full-duplex, each direction is closed independently.

The active closer usually enters a **TIME_WAIT** state. TIME_WAIT helps handle a lost final ACK and prevents delayed packets from previous connections from affecting a new connection.

Real systems may also combine flags or use `RST` for an abrupt connection termination.

**Interview answer:** Graceful TCP termination commonly uses FIN, ACK, FIN, ACK. TIME_WAIT belongs to the active closer and protects against lost acknowledgments and delayed packets.

## 9. Client-Server Model

In the **client-server model**:

- The **client** initiates a request.
- The **server** receives the request, processes it and returns a response.

For example, a browser requests a list of products from a backend server:

```text
GET /products HTTP/1.1
Host: example.com
```

The server may:

1. Receive the HTTP request.
2. Validate it.
3. Query a database.
4. Build a response.
5. Send the response to the client.

Example JSON response:

```json
{
  "products": [
    {"id": 1, "name": "Laptop"},
    {"id": 2, "name": "Keyboard"}
  ]
}
```

FastAPI provides a server-side example:

```python
from fastapi import FastAPI

app = FastAPI()


@app.get("/hello")
def hello():
    return {"message": "Hello Client"}
```

Running the application with `uvicorn main:app --host 127.0.0.1 --port 8000` makes the FastAPI application available at `127.0.0.1:8000`.

**Interview answer:** The client-server model is an architecture in which clients request services and servers process requests and return responses.

## 10. Complete Web Request Flow

Consider opening `https://example.com/products`.

### Step 1: DNS resolution

The browser resolves `example.com` to one or more IP addresses using DNS.

DNS often uses UDP for a normal query, although it can use TCP in some situations.

### Step 2: TCP connection

For HTTP/1.1 or HTTP/2 over TCP, the browser and server complete the TCP three-way handshake.

### Step 3: TLS handshake

For HTTPS, the browser and server perform a TLS handshake. TLS authenticates the server and establishes encryption keys.

### Step 4: HTTP request

The browser sends an HTTP request, for example:

```text
GET /products HTTP/1.1
Host: example.com
```

### Step 5: Server processing

The server receives the request, routes it to application code and may retrieve data from a database.

### Step 6: HTTP response

The server returns a response:

```text
HTTP/1.1 200 OK
Content-Type: application/json
```

The response body may contain product data.

### Step 7: Browser rendering

The browser processes the response and renders the page or application.

This flow combines many topics:

- Networking and protocols
- DNS and IP addresses
- TCP and ports
- TLS security
- HTTP application protocol
- Client-server communication
- OSI and TCP/IP layers

HTTP/3 is a modern exception to the HTTP/2 example because it uses QUIC, which operates over UDP instead of TCP.