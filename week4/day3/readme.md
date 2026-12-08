# Week 4 - Day 3: Thread Synchronization

This guide explains thread synchronization concepts covered in this lesson:

1. Synchronization
2. Race conditions
3. Critical sections
4. Mutexes and locks
5. Semaphores
6. Condition variables
7. Producer-consumer problem
8. Python GIL and race conditions

## 1. Why Synchronization Is Required

Threads in the same process share process memory. They can access the same global variables, objects and data structures.

For example, a banking application may have two threads:

- Thread A adds 500 to an account.
- Thread B subtracts 300 from an account.

The initial balance is 1000, so the expected result is:

```text
1000 + 500 - 300 = 1200
```

Without synchronization, concurrent read-modify-write operations may produce an incorrect result.

**Synchronization** is the coordination of threads or processes so that shared resources are accessed safely and data remains consistent.

**Interview answer:**

> Synchronization coordinates concurrent threads or processes to ensure safe access to shared resources and prevent inconsistent results.

## 2. Race Condition

A **race condition** occurs when multiple threads access and modify shared data concurrently, and the final result depends on the timing or order of their execution.

Consider this balance:

```python
balance = 1000
```

Thread A deposits 500:

```python
balance += 500
```

Thread B withdraws 300:

```python
balance -= 300
```

Although each line looks like one operation, it may conceptually involve:

1. Reading the current balance.
2. Performing the calculation.
3. Writing the updated balance.

### 2.1 Possible Incorrect Execution

```text
Initial balance: 1000

Thread A reads:  1000
Thread B reads:  1000

Thread A calculates: 1000 + 500 = 1500
Thread B calculates: 1000 - 300 = 700

Thread A writes: 1500
Thread B writes: 700

Final balance: 700
```

The expected balance was 1200, but Thread B overwrote Thread A's update. Both operations were valid individually, but their interleaving was incorrect.

The result is unpredictable because scheduling can change the execution order. A later run may produce the correct or incorrect result.

### 2.2 Python Counter Example

```python
import threading

counter = 0


def increment():
    global counter

    for _ in range(100_000):
        counter += 1


thread1 = threading.Thread(target=increment)
thread2 = threading.Thread(target=increment)

thread1.start()
thread2.start()
thread1.join()
thread2.join()

print(counter)
```

The expected result is 200,000. However, unsynchronized read-modify-write operations can make the result smaller.

### 2.3 Common Causes

- Multiple threads access the same mutable data.
- Shared data is updated without synchronization.
- A context switch occurs between read and write operations.
- An operation consists of multiple internal steps.
- Execution order is not deterministic.

**Interview answer:**

> A race condition occurs when multiple threads access shared data concurrently and the result depends on the timing or order of execution. Synchronization mechanisms such as locks prevent unsafe interleaving.

## 3. Critical Section

The **critical section** is the part of a program that accesses or modifies a shared resource.

Example:

```python
balance += 500
```

This is a critical section because `balance` is shared.

### 3.1 Program Sections

In operating-system synchronization, a process or thread can be divided conceptually into four sections:

| Section | Purpose |
|---|---|
| Entry section | Requests permission to enter the critical section |
| Critical section | Accesses or modifies shared resources |
| Exit section | Releases synchronization resources |
| Remainder section | Executes the remaining non-critical code |

Example:

```python
def update_balance(lock):
    # Entry section
    lock.acquire()

    try:
        # Critical section
        global balance
        balance += 500
    finally:
        # Exit section
        lock.release()

    # Remainder section
    print("Transaction completed")
```

### 3.2 Requirements of a Critical-Section Solution

A correct solution must provide:

#### Mutual Exclusion

At most one thread can execute the critical section at a time.

#### Progress

If the critical section is empty and threads are waiting to enter, at least one thread must eventually be allowed to enter. The solution must not block progress unnecessarily.

#### Bounded Waiting

After a thread requests entry, it must receive access within a finite number of attempts or turns. It must not wait indefinitely.

**Interview answer:**

> A critical section is code that accesses shared resources. A valid solution must ensure mutual exclusion, progress and bounded waiting.

## 4. Mutex and Lock

A **mutex** is a mutual-exclusion synchronization mechanism. It allows only one thread to execute a protected critical section at a time.

A washroom with a single-person occupancy provides an analogy:

- Student A enters and locks the door.
- Student B waits outside.
- Student A exits and unlocks the door.
- Student B can now enter.

### 4.1 Python Lock

Python's `threading` module provides `threading.Lock()`:

```python
import threading

lock = threading.Lock()
```

Important methods:

```python
lock.acquire()
lock.release()
```

### 4.2 How a Lock Works

1. The lock is initially available.
2. Thread A acquires it.
3. Thread B tries to acquire it.
4. Thread B waits because the lock is unavailable.
5. Thread A exits the critical section.
6. Thread A releases the lock.
7. Thread B acquires the lock and continues.

### 4.3 Correct Python Example

```python
import threading

counter = 0
lock = threading.Lock()


def increment():
    global counter

    for _ in range(100_000):
        with lock:
            counter += 1


thread1 = threading.Thread(target=increment)
thread2 = threading.Thread(target=increment)

thread1.start()
thread2.start()
thread1.join()
thread2.join()

print(counter)
```

The `with lock:` block:

- Acquires the lock.
- Executes the protected code.
- Releases the lock automatically, including in many exception situations.

The lock protects only the code inside the block. Other code can continue concurrently.

### 4.4 Lock vs. No Lock

| Without Lock | With Lock |
|---|---|
| Shared updates may interleave | Shared updates are protected |
| Final result may be incorrect | Threads enter one at a time |
| Race condition remains possible | Correct synchronization is enforced |

**Interview answer:**

> A mutex allows only one thread at a time to enter a protected critical section. Python provides `threading.Lock` for this purpose.

### 4.5 Important Lock Detail

A Python `threading.Lock` is not a strict ownership-based mutex in every sense. Another thread can technically call `release()` if used incorrectly.

Code should always release a lock in the thread that acquired it, preferably using `with lock`.

## 5. Semaphore

A **semaphore** controls access to a limited number of permits or resources.

Consider a computer lab with:

- Three available computers
- Ten students waiting

Only three students should use the computers at the same time.

A semaphore with an initial value of three has three permits.

```text
Semaphore value = 3

Thread A acquires: 2 permits remain
Thread B acquires: 1 permit remains
Thread C acquires: 0 permits remain
Thread D waits

Thread A releases: 1 permit becomes available
Thread D may acquire it
```

### 5.1 Python Implementation

```python
import threading
import time

semaphore = threading.Semaphore(3)


def access_resource(thread_id):
    with semaphore:
        print(f"Thread {thread_id}: resource acquired")
        time.sleep(2)
        print(f"Thread {thread_id}: resource released")


threads = [
    threading.Thread(target=access_resource, args=(i,))
    for i in range(10)
]

for thread in threads:
    thread.start()

for thread in threads:
    thread.join()
```

At most three threads execute the `with semaphore:` block simultaneously.

### 5.2 Binary Semaphore

A binary semaphore has values 0 or 1.

It can allow one thread to access a resource, but it does not have a Python `threading` mutex's exact ownership model.

### 5.3 Counting Semaphore

A counting semaphore supports values from zero through a configured maximum.

It can manage multiple copies of a resource:

- Database connections
- Worker slots
- Network connections
- Thread-pool capacity

### 5.4 Mutex vs. Semaphore

| Mutex | Semaphore |
|---|---|
| Used for mutual exclusion | Used to count available resource permits |
| Allows one thread into a critical section | May allow multiple threads |
| Represents exclusive ownership | Represents permit availability |
| Python example: `threading.Lock()` | Python example: `threading.Semaphore(n)` |

**Interview answer:**

> A semaphore maintains a permit count and controls how many threads can access a resource simultaneously. A mutex is generally used for exclusive access to one critical section.

## 6. Condition Variable

Synchronization is also required when a thread must wait for a particular state or condition.

### 6.1 Busy Waiting

A consumer waiting for an item may write:

```python
while not queue:
    pass
```

This is **busy waiting**. The thread consumes CPU while repeatedly checking the condition.

A condition variable provides a better mechanism.

### 6.2 Definition

A **condition variable** allows threads to wait until a condition becomes true and allows another thread to notify waiting threads when the state changes.

Python provides:

```python
condition = threading.Condition()
```

| Method | Purpose |
|---|---|
| `wait()` | Releases the associated lock and waits |
| `notify()` | Wakes one waiting thread |
| `notify_all()` | Wakes all waiting threads |
| `acquire()` | Acquires the associated lock |
| `release()` | Releases the associated lock |

### 6.3 How `wait()` Works

Suppose a consumer owns the condition lock and finds an empty queue:

1. It calls `condition.wait()`.
2. The thread enters the waiting state.
3. The associated lock is released automatically.
4. A producer acquires the lock.
5. The producer adds an item.
6. The producer calls `notify()` or `notify_all()`.
7. The consumer wakes up but must reacquire the lock.
8. The consumer checks the condition again.

A notification does not mean that the waiting thread executes immediately. It first competes to reacquire the lock.

### 6.4 Why Use `while`, Not `if`

```python
with condition:
    while len(queue) == 0:
        condition.wait()

    item = queue.pop(0)
```

The condition should be checked using `while` because:

- A thread may wake without the condition becoming true.
- Two consumers may wake at the same time.
- Another consumer may remove the item first.
- Spurious wakeups are possible.

Using `if` could allow the thread to continue even when the condition is no longer satisfied.

**Interview answer:**

> A condition variable allows threads to wait without busy waiting. `wait()` suspends a thread and releases the lock, while `notify()` or `notify_all()` wakes waiting threads.

## 7. Producer-Consumer Problem

The producer-consumer problem is a synchronization pattern in which producers add data to a shared buffer and consumers remove and process it.

Examples include:

- Video frames captured and processed by a background thread
- HTTP requests placed in a queue and handled by workers
- Log messages produced and written to a file
- Jobs submitted to a worker pool

### 7.1 Bounded Buffer

A **bounded buffer** has a fixed capacity.

```text
Capacity = 3

[Item 1] [Item 2] [Item 3]
```

Two waiting conditions are important:

| State | Required Behavior |
|---|---|
| Buffer is empty | Consumers wait |
| Buffer is full | Producers wait |

### 7.2 Synchronization Components

| Component | Responsibility |
|---|---|
| Shared queue | Stores produced items |
| Mutex or condition lock | Protects queue access |
| Empty condition | Makes consumers wait |
| Full condition | Makes producers wait |
| Producer | Adds items |
| Consumer | Removes items |

### 7.3 Python Example

```python
import threading
import time

buffer = []
capacity = 3
condition = threading.Condition()


def producer():
    for item in range(5):
        with condition:
            while len(buffer) == capacity:
                condition.wait()

            buffer.append(item)
            print("Produced:", item)
            condition.notify_all()

        time.sleep(0.1)


def consumer():
    for _ in range(5):
        with condition:
            while len(buffer) == 0:
                condition.wait()

            item = buffer.pop(0)
            print("Consumed:", item)
            condition.notify_all()

        time.sleep(0.2)


producer_thread = threading.Thread(target=producer)
consumer_thread = threading.Thread(target=consumer)

consumer_thread.start()
producer_thread.start()

producer_thread.join()
consumer_thread.join()
```

Producer flow:

1. Acquire the condition lock.
2. Check whether the buffer is full.
3. Wait if the buffer is full.
4. Add the item.
5. Notify waiting consumers.

Consumer flow:

1. Acquire the condition lock.
2. Check whether the buffer is empty.
3. Wait if the buffer is empty.
4. Remove the item.
5. Notify waiting producers.

This implementation uses a condition variable. A semaphore-based implementation is also possible.

**Interview answer:**

> The producer-consumer problem coordinates producers and consumers sharing a bounded buffer. A mutex protects the buffer, and condition variables or semaphores manage empty and full states.

## 8. Python GIL and Race Conditions

CPython uses the **Global Interpreter Lock (GIL)**.

The GIL is an interpreter-level lock that generally allows only one thread to execute CPython bytecode at a time.

This does not mean that Python applications cannot have race conditions.

### 8.1 Why Race Conditions Still Exist

The GIL does not protect arbitrary application-level operations.

Examples:

- `counter += 1` may involve read, calculate and write steps.
- Thread switches can occur between these steps.
- I/O operations can release the GIL.
- Native code in some libraries can execute outside Python bytecode.
- Python's GIL behavior differs across Python implementations and versions.

Therefore, shared mutable data still requires explicit synchronization such as locks or condition variables.

### 8.2 GIL vs. Synchronization

| GIL | Application Synchronization |
|---|---|
| Interpreter-level bytecode execution mechanism | Controls access to application resources |
| Does not make all operations atomic | Protects logical operation sequences |
| Does not prevent every race condition | Prevents unsafe shared-data interleaving |
| Mainly relevant to CPython | Relevant in Python threads and other runtimes |

**Interview answer:**

> The GIL does not eliminate race conditions because it does not provide atomicity for arbitrary application operations. Shared mutable data still requires explicit locks or other synchronization.

## 9. Synchronization Concept Map

| Concept | One-line Meaning |
|---|---|
| Synchronization | Coordination of concurrent threads or processes |
| Race condition | Incorrect result depends on execution timing |
| Critical section | Code that accesses shared resources |
| Mutual exclusion | Only one thread enters the critical section |
| Progress | Waiting threads are not permanently blocked unnecessarily |
| Bounded waiting | A requesting thread enters within a finite number of turns |
| Mutex/Lock | Allows exclusive access to a critical section |
| Semaphore | Controls access using permits |
| Condition variable | Allows threads to wait and receive notifications |
| Producer-consumer | Coordinates producers and consumers sharing a buffer |

## 10. Quick Revision

```text
Race Condition
    -> Unsafe concurrent access
    -> Non-deterministic result
    -> Use synchronization

Critical Section
    -> Shared resource access
    -> Protect with entry and exit sections

Mutex
    -> One thread at a time

Semaphore
    -> Limited permits or resources

Condition Variable
    -> Wait while a condition is false
    -> Notify when the state changes

Producer-Consumer
    -> Shared bounded buffer
    -> Producer adds; consumer removes

GIL
    -> CPython interpreter lock
    -> Does not eliminate application race conditions
```
