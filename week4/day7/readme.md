# Week - 3,4 Final Project Readme

# Socket Server Monitor

A Python-based networking and system monitoring project that demonstrates multi-client TCP communication and real-time system resource monitoring.

The project implements threaded and asynchronous TCP servers using Python's `threading` and `asyncio` modules. It also includes a shared command protocol, an interactive TCP client, concurrent load testing, and a system monitoring utility built with `psutil`.

The project explores concurrent programming, socket communication, process management, system resource monitoring, signal handling, and file-based logging.

## Features

### TCP Server Monitoring

- **Threaded TCP Server:** Handles multiple clients using a separate thread for each client.
- **Async TCP Server:** Handles multiple clients using Python's `asyncio` event loop.
- **Shared Protocol Parser:** Both servers use the same command-processing logic.
- **Newline-Delimited Message Framing:** Handles TCP's stream-based communication.
- **Interactive TCP Client:** Connects to the server and sends commands.
- **Concurrent Load Testing:** Tests server performance with multiple simultaneous clients.
- **File-Based Logging:** Records server startup, client connections, received commands, and disconnections.

### System Monitoring

- **CPU Monitoring:** Collects CPU utilization using `psutil`.
- **Memory Monitoring:** Tracks overall system memory utilization.
- **Disk Monitoring:** Tracks disk usage.
- **Top 5 Processes:** Identifies the five processes consuming the most memory.
- **System Command Execution:** Executes Windows system commands using Python's `subprocess` module.
- **Signal Handling:** Supports SIGINT and SIGTERM for graceful shutdown.
- **Monitoring Logs:** Records system metrics, process information, command execution results, and application lifecycle events.

## Tech Stack

- Python 3
- Socket Programming
- TCP/IP
- Threading
- asyncio
- Concurrent Futures
- psutil
- subprocess
- Signal Handling
- Python Logging

## Project Structure

```text
socket-server-monitor/
│
├── README.md
│
├── server/
│   ├── threaded.py
│   ├── async_server.py
│   └── protocol.py
│
├── client/
│   ├── client.py
│   └── load_test.py
│
├── monitor/
│   └── collector.py
│
└── logs/
    ├── server.log
    └── monitor.log
```

## Architecture

### TCP Server Architecture

The project provides two server implementations that share the same protocol parser.

```text
                  TCP Clients
                       |
             +---------+---------+
             |                   |
       Threaded Server       Async Server
        Port: 5000            Port: 5001
             |                   |
             +---------+---------+
                       |
                protocol.py
                       |
              Command Processing
                       |
              PING / ECHO / QUIT
                       |
                TCP Response
                       |
                     Client
```

Both servers use TCP sockets and newline-delimited messages. The shared protocol module ensures consistent command handling across both implementations.

### System Monitor Architecture

```text
                 collector.py
                       |
             +---------+---------+
             |         |         |
            CPU      Memory     Disk
             |         |         |
             +---------+---------+
                       |
                Top 5 Processes
                       |
                System Command
                   (tasklist)
                       |
                Python Logging
                       |
                 monitor.log
                       |
              Signal Handling
                       |
                Graceful Stop
```

The system monitor periodically collects system resource information, identifies the top five memory-consuming processes, executes a system command, and records the collected information in a log file.

## Supported Commands

| Command | Description | Example Response |
|---|---|---|
| `PING` | Checks whether the server is responding | `PONG` |
| `ECHO <message>` | Returns the supplied message | Same message |
| `QUIT` | Closes the client connection gracefully | `Goodbye!` |
| Unknown command | Returns an error message | `ERROR Unknown command` |

### Example

```text
Client: PING
Server: PONG

Client: ECHO Hello Server
Server: Hello Server

Client: QUIT
Server: Goodbye!
```

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/arjun612410/socket-server-monitor
cd socket-server-monitor
```

### 2. Install Dependencies

Install `psutil` for system monitoring:

```bash
pip install psutil
```

## How to Run

### 1. Run the Threaded Server

Open a terminal in the project root directory:

```bash
python -m server.threaded
```

The threaded server listens on:

```text
127.0.0.1:5000
```

### 2. Run the Async Server

Open another terminal:

```bash
python -m server.async_server
```

The asynchronous server listens on:

```text
127.0.0.1:5001
```

### 3. Run the Client

Open another terminal.

Configure the client port in `client/client.py`:

- Port `5000` for the threaded server.
- Port `5001` for the async server.

Run:

```bash
python client/client.py
```

You can now interact with the server using the supported commands.

## Load Testing

The project includes a load-testing script that creates concurrent clients using `ThreadPoolExecutor`.

Each client:

1. Connects to the selected TCP server.
2. Sends a `PING` command and validates the `PONG` response.
3. Sends a `QUIT` command and validates the `Goodbye!` response.
4. Closes its connection.

Run the load test against the threaded server:

```bash
python client/load_test.py 5000
```

Run it against the async server:

```bash
python client/load_test.py 5001
```

The script reports:

- Total number of clients
- Successful connections
- Failed clients
- Total execution time
- Client throughput

## Benchmark Results

The following table can be used to compare the threaded and asynchronous servers under different client loads.

| Number of Clients | Threaded Server Time | Async Server Time | Threaded Failures | Async Failures |
|---|---|---|---|---|
| 10 | [Measured time] | [Measured time] | [Count] | [Count] |
| 50 | [Measured time] | [Measured time] | [Count] | [Count] |

*Replace the placeholders with the actual results obtained from your load tests.*

## System Monitoring

The system monitoring utility is implemented in `monitor/collector.py` using the `psutil` library.

### Monitored Metrics

| Metric | Description |
|---|---|
| CPU Usage | Percentage of CPU utilization |
| Memory Usage | Percentage of system memory utilization |
| Disk Usage | Percentage of disk space utilization |
| Top 5 Processes | Five processes consuming the most memory |
| System Command | Executes the Windows `tasklist` command |

### Run the System Monitor

From the project root directory:

```bash
python monitor/collector.py
```

The monitor periodically collects system metrics and displays them in the terminal.

### Logging

System monitoring information is stored in:

```text
logs/monitor.log
```

The log file records:

- Monitor startup and shutdown.
- CPU, memory, and disk utilization.
- Top five memory-consuming processes.
- Process IDs and process names.
- System command execution results.

### Signal Handling

The system monitor supports graceful shutdown using signal handling.

- **SIGINT:** Triggered using `Ctrl + C`.
- **SIGTERM:** Requests the process to terminate gracefully.

When a termination signal is received, the monitor stops its main loop and records a clean shutdown message in the log file.

## Error Handling

The project includes basic error handling for:

- Processes that terminate during monitoring.
- Processes for which access is denied.
- Subprocess execution failures and timeouts.
- Client connection and communication errors.
- Graceful shutdown through signal handling.

## Learning Outcomes

Through this project, the following concepts were implemented and explored:

- TCP socket programming and client-server communication.
- Concurrent programming using threads.
- Asynchronous programming using `asyncio`.
- Protocol design and message framing.
- Concurrent client load testing.
- Operating system process and resource monitoring.
- CPU, memory, and disk utilization.
- Subprocess management.
- Signal handling and graceful shutdown.
- File-based application logging.

## Future Improvements

- Add a graphical dashboard for real-time system metrics.
- Implement cross-platform system command support.
- Add configurable monitoring intervals.
- Track historical system resource usage.
- Export monitoring data in CSV format.

## Author

**Arjun Pant**