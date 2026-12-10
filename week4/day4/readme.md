# Week 4 - Day 4: Deadlocks and Inter-Process Communication

This guide explains the concepts covered in this lesson:

1. Deadlocks
2. Python deadlock example
3. Coffman conditions
4. Deadlock prevention
5. Lock ordering
6. Inter-process communication
7. Pipes
8. Shared memory
9. Signals
10. Interrupts vs. signals

## 1. Deadlock

A **deadlock** occurs when two or more threads or processes are permanently blocked because each thread or process is waiting for a resource held by another.

Consider two friends:

- Rahul holds a pen and waits for a notebook.
- Aman holds a notebook and waits for a pen.

```text
Rahul  -> holds pen, waits for notebook
Aman   -> holds notebook, waits for pen
```

Neither person can continue, and neither will voluntarily release the held resource.

**Interview answer:**

> A deadlock is a state in which two or more processes or threads are blocked, each waiting for a resource held by another participant.

## 2. Deadlock in Python

Python threads can deadlock when they acquire locks in conflicting orders.

```python
import threading
import time

lock_a = threading.Lock()
lock_b = threading.Lock()


def task1():
    with lock_a:
        print("Thread 1 acquired Lock A")
        time.sleep(1)

        with lock_b:
            print("Thread 1 acquired Lock B")


def task2():
    with lock_b:
        print("Thread 2 acquired Lock B")
        time.sleep(1)

        with lock_a:
            print("Thread 2 acquired Lock A")


thread1 = threading.Thread(target=task1)
thread2 = threading.Thread(target=task2)

thread1.start()
thread2.start()
thread1.join()
thread2.join()
```

Possible execution:

| Step | Thread 1 | Thread 2 |
|---|---|---|
| 1 | Acquires Lock A | Acquires Lock B |
| 2 | Holds Lock A and waits for Lock B | Holds Lock B and waits for Lock A |
| 3 | Permanently blocked | Permanently blocked |

The deadlock depends on scheduling and timing. One thread can complete before the other starts, in which case the program may not deadlock.

Using `with lock:` only manages the lock lifecycle. It does not prevent conflicting acquisition orders.

## 3. Coffman Conditions

A deadlock is possible only when all four of the following Coffman conditions are present simultaneously:

1. Mutual exclusion
2. Hold and wait
3. No preemption
4. Circular wait

### 3.1 Mutual Exclusion

The resource can be used by only one thread or process at a time.

Example:

```python
lock = threading.Lock()
```

If Thread 1 holds the lock, Thread 2 cannot acquire it at the same time.

Real-life example:

- A single-person washroom
- A printer with exclusive access
- A locked file

### 3.2 Hold and Wait

A thread holds at least one resource while waiting to acquire another.

```text
Thread 1:
    Holds Lock A
    Waits for Lock B
```

This is known as holding and waiting.

### 3.3 No Preemption

A resource cannot be forcibly taken from a thread or process. The current owner must release it.

For example, Thread 2 cannot forcibly take Lock A from Thread 1. Lock A becomes available only when Thread 1 releases it.

### 3.4 Circular Wait

The waiting threads form a circular chain:

```text
Thread 1 waits for a resource held by Thread 2
Thread 2 waits for a resource held by Thread 3
Thread 3 waits for a resource held by Thread 1
```

This chain prevents every waiting thread from progressing.

### 3.5 Coffman Conditions Summary

| Condition | Simple Meaning |
|---|---|
| Mutual exclusion | A resource cannot be shared simultaneously |
| Hold and wait | A thread holds one resource and requests another |
| No preemption | Resources cannot be forcibly taken |
| Circular wait | Waiting threads form a cycle |

**Interview answer:**

> For a deadlock, mutual exclusion, hold and wait, no preemption and circular wait must all be present.

## 4. Deadlock Prevention

Deadlock can be prevented by breaking at least one Coffman condition.

### 4.1 Break Mutual Exclusion

Use a resource that can be safely shared.

Example:

- Replace exclusive access with a read-only shared object.
- Use a thread-safe service instead of direct resource access.

This is not always possible, especially for non-shareable hardware or critical sections.

### 4.2 Break Hold and Wait

Require a thread to acquire all required resources before continuing.

Alternatives include:

- Acquire all necessary locks together.
- Release held resources before requesting new ones.
- Retry acquisition using a timed or non-blocking lock.

Python locks can provide `timeout` behavior with `acquire(timeout=...)`.

### 4.3 Break No Preemption

Allow the operating system or application to release or reclaim resources according to a policy.

Preemption is not practical for every resource, so it is less common in simple Python applications.

### 4.4 Break Circular Wait

Require all threads to acquire locks in one global order.

This is the most practical prevention strategy for multi-lock Python programs.

## 5. Lock Ordering

**Lock ordering** requires every thread to acquire multiple locks in the same predefined order.

Bad ordering:

```python
def task1():
    with lock_a:
        with lock_b:
            pass


def task2():
    with lock_b:
        with lock_a:
            pass
```

Correct ordering:

```python
def task1():
    with lock_a:
        with lock_b:
            print("Task 1 running")


def task2():
    with lock_a:
        with lock_b:
            print("Task 2 running")
```

Both threads acquire `lock_a` before `lock_b`.

### 5.1 Internal Working

Suppose:

```python
lock_a = threading.Lock()
lock_b = threading.Lock()
lock_c = threading.Lock()
```

Define the global order:

```text
A < B < C
```

Rules:

- A thread may acquire A and then B.
- A thread may acquire B and then C.
- A thread must not acquire C and later try to acquire A.

Fixed increasing order prevents a thread from holding a later lock while waiting for an earlier lock.

**Interview answer:**

> Lock ordering prevents circular wait by requiring every thread to acquire locks in the same predefined order.

## 6. Inter-Process Communication

Threads in the same process share memory. Separate processes usually have separate address spaces.

For example:

```text
Process A: data_collector.py
Process B: dashboard.py
```

Process A collects CPU usage, while Process B displays it. Process B cannot directly access a normal variable belonging to Process A.

**Inter-Process Communication (IPC)** provides mechanisms for processes to exchange data and coordinate work.

Without IPC:

```text
Process A memory: data = 100
Process B memory: data unavailable
```

With IPC:

```text
Process A -> IPC mechanism -> Process B
```

### 6.1 Common IPC Mechanisms

| Mechanism | Purpose |
|---|---|
| Pipe | Sends messages between processes |
| Shared memory | Shares a common memory region |
| Message queue | Exchanges structured messages |
| Socket | Communicates locally or over a network |
| File | Stores data that another process reads |

Pipes and shared memory are commonly used in local process communication.

## 7. Pipes

A **pipe** is a communication channel through which one process sends data to another process.

A useful analogy is a water pipe:

- One end sends data.
- The other end receives data.

```text
Sender -> pipe -> Receiver
```

Python's `multiprocessing.Pipe()` creates two connection endpoints.

```python
from multiprocessing import Pipe

parent_conn, child_conn = Pipe()
```

By default, `Pipe()` creates a duplex connection, meaning both endpoints can send and receive.

### 7.1 Parent-Child Pipe Example

```python
from multiprocessing import Process, Pipe


def child_process(conn):
    message = conn.recv()
    print("Child received:", message)
    conn.send("Hello from child!")
    conn.close()


if __name__ == "__main__":
    parent_conn, child_conn = Pipe()

    process = Process(
        target=child_process,
        args=(child_conn,),
    )
    process.start()

    parent_conn.send("Hello from parent!")
    print(parent_conn.recv())

    process.join()
    parent_conn.close()
```

Expected output:

```text
Child received: Hello from parent!
Hello from child!
```

### 7.2 Pipe Communication Flow

1. The parent creates the pipe.
2. The parent creates a child process.
3. The child receives its connection endpoint.
4. The parent sends a message.
5. The child receives the message.
6. The child sends a reply.
7. The parent receives the reply.

### 7.3 Pipe Methods

| Method | Purpose |
|---|---|
| `send(data)` | Sends a pickled Python object |
| `recv()` | Receives data and waits for a message if necessary |
| `close()` | Closes a connection endpoint |

`recv()` is a blocking operation. Deadlocks or waiting can occur if both processes are waiting to receive and neither sends a message.

### 7.4 Pipe vs. Socket

| Pipe | Socket |
|---|---|
| Usually used for local or related processes | Can communicate locally or across a network |
| Parent-child communication is common | Supports client-server communication |
| Lower overhead for local communication | Adds network protocol and addressing concepts |

**Interview answer:**

> A pipe provides a byte or message channel for process communication. `send()` transmits data and `recv()` receives data.

## 8. Shared Memory

**Shared memory** gives multiple processes access to the same memory region.

```text
Process A ──┐
            ├──> Shared Memory: counter = 0
Process B ──┘
```

Shared memory can efficiently transfer large data because it avoids copying the complete data through a pipe for every operation.

Shared memory does not provide automatic synchronization. Processes must protect shared updates with a lock.

### 8.1 Race Condition with Shared Memory

If two processes read a counter value of zero and both increment it incorrectly:

```text
Initial counter: 0

Process A reads 0
Process B reads 0

Process A calculates 0 + 1
Process B calculates 0 + 1

Process A writes 1
Process B writes 1

Final counter: 1
```

The correct result is two increments, so the final value should be 2.

Shared memory requires explicit synchronization:

```python
lock = multiprocessing.Lock()
```

### 8.2 Python Shared Memory Example

Python's `multiprocessing.shared_memory` module provides OS-backed shared memory.

```python
from multiprocessing import shared_memory
import struct

shm = shared_memory.SharedMemory(
    create=True,
    size=4,
)

struct.pack_into("i", shm.buf, 0, 0)

value = struct.unpack_from("i", shm.buf, 0)[0]
print("Initial value:", value)

struct.pack_into("i", shm.buf, 0, value + 1)

value = struct.unpack_from("i", shm.buf, 0)[0]
print("Updated value:", value)

shm.close()
shm.unlink()
```

The example uses:

- `"i"` for a 4-byte signed integer
- `shm.buf` as the shared memory buffer
- Offset `0` as the first byte
- `pack_into()` to write an integer
- `unpack_from()` to read an integer

### 8.3 Sharing Memory with a Child

The parent passes `shm.name` to a child process.

```python
from multiprocessing import Process, shared_memory


def child_process(shm_name):
    child_shm = shared_memory.SharedMemory(name=shm_name)

    # Read or update child_shm.buf here.

    child_shm.close()


shm = shared_memory.SharedMemory(create=True, size=4)

process = Process(
    target=child_process,
    args=(shm.name,),
)
process.start()
process.join()

shm.close()
shm.unlink()
```

### 8.4 Cleanup

```python
shm.close()
shm.unlink()
```

- `close()` closes the current process's handle.
- `unlink()` removes or schedules the resource for removal.

Each process should close its own handle. The creator process generally calls `unlink()`.

**Interview answer:**

> Shared memory allows processes to access a common memory region efficiently. It requires explicit synchronization because it does not prevent race conditions automatically.

## 9. Signals

A **signal** is an asynchronous notification sent to a process.

Examples include:

- `SIGINT`: Interrupt request, commonly Ctrl+C
- `SIGTERM`: Request for graceful termination
- `SIGKILL`: Forced termination

### 9.1 SIGINT

SIGINT represents an interrupt request.

Users commonly generate it by pressing Ctrl+C in a terminal.

Python can handle it with `signal.signal()`:

```python
import signal
import time


def handler(signum, frame):
    print("Interrupt received")


signal.signal(signal.SIGINT, handler)

while True:
    print("Program running...")
    time.sleep(1)
```

### 9.2 SIGTERM

SIGTERM requests process termination.

On Linux:

```text
kill -TERM <pid>
```

A process can catch SIGTERM and perform cleanup before stopping.

SIGTERM is preferred for normal shutdown requests.

### 9.3 SIGKILL

SIGKILL forcibly terminates a process.

On Linux:

```text
kill -9 <pid>
```

A process cannot catch or ignore SIGKILL. Cleanup code does not run.

SIGKILL should be the last resort.

### 9.4 Signal Comparison

| Signal | Meaning | Can Be Handled? |
|---|---|---|
| SIGINT | Interrupt request | Yes |
| SIGTERM | Termination request | Yes |
| SIGKILL | Forced termination | No |

## 10. Handling Signals in Python

The `signal.signal()` function registers a handler:

```python
signal.signal(signal.SIGINT, handler)
```

The handler signature is:

```python
def handler(signum, frame):
    pass
```

- `signum`: Numeric signal identifier
- `frame`: Interrupted Python execution frame

Example:

```python
import signal


def handler(signum, frame):
    if signum == signal.SIGINT:
        print("Ctrl+C received")
    elif signum == signal.SIGTERM:
        print("Termination requested")


signal.signal(signal.SIGINT, handler)
signal.signal(signal.SIGTERM, handler)
```

## 11. Graceful Shutdown

A **graceful shutdown** stops a process safely instead of terminating it abruptly.

A monitoring application may need to:

- Stop collecting metrics.
- Flush pending data.
- Close a log file.
- Close database or network connections.
- Stop worker threads.

Example:

```python
import signal
import time

running = True


def handler(signum, frame):
    global running
    print("Shutdown requested...")
    running = False


signal.signal(signal.SIGINT, handler)
signal.signal(signal.SIGTERM, handler)

while running:
    print("Monitoring...")
    time.sleep(1)

print("Cleaning up...")
print("Program stopped safely.")
```

The handler sets a flag. The main loop finishes naturally, which creates an opportunity to perform cleanup.

### 11.1 Signal Handler Caution

Signal handlers should be short and simple.

Avoid in a signal handler:

- Long blocking operations
- Complex lock acquisition
- Heavy file or network operations
- Unsafe recursive cleanup

Python signal handlers execute in the context of the main interpreter thread. Low-level hardware interrupts and Python process signals are related at the operating-system level but remain different concepts.

## 12. Interrupt vs. Signal

### 12.1 Interrupt

A **hardware or software interrupt** is an event that temporarily pauses CPU execution so that an interrupt handler can respond.

Examples include:

- Timer interrupts
- Keyboard input
- Disk I/O completion
- Network device events

Typical flow:

```text
CPU executes instructions
        |
        v
Interrupt occurs
        |
        v
CPU pauses current work
        |
        v
Interrupt handler executes
        |
        v
CPU resumes previous work
```

### 12.2 Signal vs. Interrupt

| Signal | Interrupt |
|---|---|
| Process-level notification | CPU or OS-level event |
| Delivered to a process | Raised by hardware or software |
| Example: SIGINT or SIGTERM | Example: timer or keyboard interrupt |
| Handled by a process signal handler | Handled by kernel or interrupt-handler code |

The concepts can be connected:

```text
Keyboard press
    -> Hardware interrupt
    -> Operating-system processing
    -> SIGINT delivered to a foreground process
```

They are related but not the same thing.

## 13. Quick Revision

| Topic | One-line Meaning |
|---|---|
| Deadlock | Threads or processes wait indefinitely in a circular resource dependency |
| Mutual exclusion | A resource allows exclusive access |
| Hold and wait | A thread holds one resource and waits for another |
| No preemption | Resources cannot be forcibly taken |
| Circular wait | Waiting threads form a cycle |
| Lock ordering | All threads acquire locks in the same predefined order |
| IPC | Communication and coordination between processes |
| Pipe | A communication channel between processes |
| Shared memory | A common memory region shared by processes |
| Signal | Asynchronous notification delivered to a process |
| SIGINT | Interrupt request |
| SIGTERM | Graceful termination request |
| SIGKILL | Forced process termination |
| Graceful shutdown | Safely stop a process and perform cleanup |
| Interrupt | CPU event that pauses execution for handling |

### Interview Summary

- Deadlock requires mutual exclusion, hold and wait, no preemption and circular wait.
- Fixed lock ordering is a practical way to prevent circular wait.
- IPC is required because separate processes generally have separate memory spaces.
- Pipes provide explicit message communication.
- Shared memory provides fast local data sharing but requires locks.
- SIGINT and SIGTERM can be handled; SIGKILL cannot be handled.
- Signals notify processes, while interrupts notify the CPU or operating system about events.