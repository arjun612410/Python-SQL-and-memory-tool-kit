# Week 4 - Day 1: Processes, Threads, and Operating System Fundamentals

This guide explains the operating system concepts covered in this lesson:

1. Programs, processes, and threads
2. Process Control Block (PCB)
3. Process states
4. Context switching
5. What threads share
6. Shared-memory advantages and race conditions

## 1. Program vs. Process vs. Thread

### 1.1 Program

A **program** is a passive set of instructions stored on disk that describes how to perform a task.

For example:

```python
a = 10
b = 20
result = a + b
print(result)
```

Before it is executed, this Python code is only a program. It becomes a process when the operating system starts its execution.

**English definition:** A program is a set of instructions stored on disk.

### 1.2 Process

A **process** is an instance of a program that is currently being executed.

When a program starts, the operating system:

- Allocates memory and resources.
- Assigns a process ID.
- Creates an execution environment.
- Starts or schedules execution.

Examples include VS Code, Chrome, Spotify, and a running Python script.

An application does not always use only one process. Chrome and VS Code, for example, may use multiple processes for different responsibilities.

A process generally has:

| Resource | Purpose |
|---|---|
| Code section | Stores program instructions |
| Data section | Stores global and static data |
| Heap | Stores dynamically allocated memory |
| Stack | Stores function calls and local execution data |
| Open resources | Represents files, sockets, and devices |
| Process ID | Identifies the process to the operating system |

For example:

```python
x = 100


def calculate():
    y = 200
    return x + y


print(calculate())
```

During execution:

- `x` belongs to the program's data area.
- `y` belongs to the active function's execution stack.
- The function call and return information are managed using the stack.

**English definition:** A process is a program in execution with its own memory, resources, and execution state.

### 1.3 Thread

A **thread** is the smallest sequence of instructions that an operating system can schedule inside a process.

A process can contain multiple threads. For example, a browser process may use one thread for page loading, another for interface operations, and another for downloads.

```text
             Process
          /      |      \
      Thread 1  Thread 2  Thread 3
```

Each thread has its own:

- Thread ID
- Program counter
- CPU register values
- Stack

Threads in the same process share:

- Code
- Global and static data
- Heap
- Open files
- Other process resources

**English interview answer:** A thread is an execution unit inside a process. Threads share process memory and resources but maintain their own stack, program counter, registers, and execution state.

### 1.4 Process vs. Thread

| Feature | Process | Thread |
|---|---|---|
| Meaning | Running instance of a program | Execution path inside a process |
| Memory | Own address space | Shares the process address space |
| Stack | Each process has its own process memory | Each thread has its own stack |
| Communication | Requires inter-process communication | Can use shared memory |
| Creation cost | Generally higher | Generally lower |
| Failure isolation | Better isolation | A serious failure can affect the process |

A restaurant provides a simple analogy:

- The restaurant is the process.
- The kitchen and equipment are shared process resources.
- Each chef is a thread.
- Each chef has an individual working state, but all chefs share the kitchen.

### 1.5 Multiple Processes vs. Multiple Threads

Separate programs normally run as separate processes:

```text
Program A → Process A
Program B → Process B
```

Within one program, tasks can use multiple threads:

```text
             Process A
          /             \
      Thread 1         Thread 2
```

Threads in the same process can easily access shared data because they share the same address space. Processes do not share memory automatically and use mechanisms such as pipes or sockets for inter-process communication.

**Key difference:** Processes provide stronger isolation, while threads provide cheaper and more direct shared-memory communication.

## 2. Process Control Block

An operating system may run many processes at the same time. It needs to remember:

- The process state.
- Which instruction should execute next.
- The process's CPU register values.
- Its memory and scheduling information.
- Which files or I/O operations it uses.

The operating system stores this information in a **Process Control Block (PCB)**.

A PCB is maintained for every process.

### 2.1 PCB Definition

A **Process Control Block** is an operating-system data structure that stores all information required to manage and resume a process.

A college record for a student is a useful analogy:

- Name
- Roll number
- Department
- Attendance
- Marks

Similarly, a PCB maintains a process's record:

- Process identity
- Execution state
- CPU context
- Memory information
- Resource and scheduling information

PCB implementations are operating-system-specific. The Linux and Windows kernels do not expose the same internal structures.

### 2.2 Important PCB Fields

#### 1. Process ID

The **Process ID (PID)** uniquely identifies a process within the operating system.

```text
Process A → PID 1001
Process B → PID 1002
Process C → PID 1003
```

#### 2. Process State

The PCB records whether the process is:

- New
- Ready
- Running
- Waiting
- Terminated

#### 3. Program Counter

The **program counter** identifies the next instruction that should execute.

```text
Instruction 1
Instruction 2
Instruction 3  ← Next instruction
Instruction 4
```

#### 4. CPU Registers

The PCB stores register values needed to resume execution after interruption, including general-purpose registers and architecture-specific values such as the stack pointer.

#### 5. CPU Scheduling Information

The operating system uses scheduling information to choose the next process, including:

- Process priority
- Scheduling parameters
- Queue pointers

#### 6. Memory Management Information

This includes page tables, memory mappings, address-space information, and memory limits.

#### 7. I/O Status Information

This describes resources associated with the process:

- Open files
- Allocated devices
- Pending I/O operations
- Network sockets

#### 8. Accounting Information

This may include CPU time consumed, elapsed execution time, user information, and resource usage.

**Five common interview fields:**

1. Process ID
2. Process state
3. Program counter
4. CPU registers
5. Scheduling information

**English interview answer:** A Process Control Block is an operating-system data structure that stores the process ID, state, program counter, CPU registers, scheduling information, memory information, I/O status, and accounting information.

## 3. Process States

A process does not continuously execute instructions from creation until termination. It may wait for CPU time, disk I/O, network data, or a synchronization event.

The five main states are:

1. New
2. Ready
3. Running
4. Waiting
5. Terminated

### 3.1 New

The process is being created and initialized.

```text
python app.py
```

The operating system is creating the process, loading resources, and preparing the PCB.

### 3.2 Ready

The process is prepared to execute but is waiting for CPU allocation.

```text
Process A → Running
Process B → Ready
Process C → Ready
```

Processes in the Ready state are stored in one or more scheduler queues.

**Ready does not mean waiting for an I/O event.** It means the process can execute as soon as the CPU is allocated.

### 3.3 Running

The CPU is currently executing the process's instructions.

```python
a = 10
b = 20
print(a + b)
```

The process remains in the Running state while the CPU executes its instructions.

### 3.4 Waiting or Blocked

The process waits for an event or resource that is not currently available.

Examples include:

- Waiting for a file read to complete
- Waiting for keyboard input
- Waiting for a network response
- Waiting for disk I/O
- Waiting for a lock

```python
file = open("data.txt", "r")
data = file.read()
```

The process may enter the Waiting state while the file I/O operation completes.

| Ready | Waiting |
|---|---|
| Waiting for CPU time | Waiting for an event or resource |
| CPU could execute it immediately | CPU cannot help until the event completes |

### 3.5 Terminated

The process has completed execution or has been stopped by the operating system.

```python
print("Hello")
```

After the program finishes and OS cleanup occurs, the process enters the Terminated state.

### 3.6 Process State Transitions

```text
New
 |
 v
Ready <------------------+
 |                         |
 | Scheduler allocates CPU |
 v                         |
Running -- time slice --> Ready
 |
 | Wait for I/O/event
 v
Waiting -- event completed --> Ready
 |
 | Execution complete
 v
Terminated
```

Common transitions include:

| Transition | Example |
|---|---|
| New → Ready | Process creation completes |
| Ready → Running | Scheduler gives the process CPU time |
| Running → Ready | Time slice expires or it is preempted |
| Running → Waiting | Process requests I/O or waits for an event |
| Waiting → Ready | I/O or the event completes |
| Running → Terminated | Process finishes or is stopped |

**English interview answer:** A process moves through New, Ready, Running, Waiting, and Terminated states. Ready means it waits for CPU time, while Waiting means it waits for an event or resource.

## 4. Context Switching

The CPU usually executes a process or thread for a limited period before the scheduler switches to another one.

Suppose Process A has started, then Process B, then Process C:

```text
Process A → Process B → Process C → Process A
```

Before switching, the operating system saves enough state to resume the old process or thread later. This operation is called a **context switch**.

### 4.1 Execution Context

An execution context contains information required to resume execution, including:

- Program counter
- CPU registers
- Stack pointer
- Thread or process state
- Other processor-specific state

Consider these instructions:

```text
Instruction 1
Instruction 2
Instruction 3
Instruction 4
Instruction 5
```

If the CPU executes Instructions 1 and 2 and the scheduler switches away, the operating system saves the program counter and register values. It can later restore them and resume from Instruction 3.

### 4.2 Context-Switch Steps

1. An interrupt or scheduling event occurs.
2. The scheduler saves the current process or thread context.
3. The process state is updated to Ready or Waiting.
4. The scheduler chooses the next runnable process or thread.
5. The selected process or thread context is restored.
6. Execution resumes.

Scheduling events include:

- Time quantum expiration
- I/O blocking
- A synchronization event
- A higher-priority task becoming runnable
- An interrupt

### 4.3 Context-Switch Cost

Context switching is not free. The CPU spends time saving and restoring state instead of executing application instructions.

Possible overhead includes:

- Saving and restoring registers
- Updating scheduler state
- Switching memory-management state
- Cache and TLB effects
- Additional address-space switching when processes are different

Example:

```text
CPU time:          10 milliseconds
Application work:   9 milliseconds
Switching cost:     1 millisecond
```

Frequent context switches can reduce useful CPU throughput, even though context switching is necessary for multitasking.

A process switch can be more expensive than a switch between threads in the same process because it may change address spaces and memory mappings. The exact cost depends on the operating system and hardware.

**English interview answer:** Context switching saves the execution state of the current process or thread and restores the state of another one. It is necessary for multitasking but creates scheduling and state-restoration overhead.

## 5. What Is Shared Between Threads?

Threads in the same process share common process resources, making communication faster and easier than communication between separate processes.

### 5.1 Shared Resources

Threads generally share:

| Shared resource | Explanation |
|---|---|
| Code section | Same program instructions |
| Global and static data | Same variables and global objects |
| Heap | Same dynamically allocated objects |
| Open files | Shared process file descriptors |
| Network sockets | Shared process resources |

Example:

```python
import threading

shared_list = []


def add_text(text):
    shared_list.append(text)


thread1 = threading.Thread(target=add_text, args=("Hello",))
thread2 = threading.Thread(target=add_text, args=("World",))

thread1.start()
thread2.start()
thread1.join()
thread2.join()

print(shared_list)
```

Both threads can access `shared_list` because it belongs to the process memory.

### 5.2 Resources Not Shared by Threads

Each thread still has its own execution-specific state:

- Thread ID
- Program counter
- CPU registers
- Stack

Example:

```python
def task():
    local_variable = 100
    return local_variable
```

Each thread invocation has its own local execution frame. One thread's local variable is not automatically the same variable as another thread's local variable.

Threads can also have thread-local storage for data that should belong only to that thread.

### 5.3 Advantages of Shared Memory

Shared memory provides:

- Easy communication between threads
- Less explicit copying of data
- Lower communication overhead than many IPC mechanisms
- Efficient access to large shared structures

For example, two threads can process a shared list:

```python
data = [10, 20, 30, 40, 50]


def calculate_first_half():
    return sum(data[:2])


def calculate_second_half():
    return sum(data[2:])
```

Both functions operate on the same list without copying it into a separate process.

### 5.4 Shared-Memory Problem: Race Conditions

Shared memory can be dangerous if multiple threads read and modify the same data without synchronization.

Consider a bank balance:

```text
Initial balance = ₹1,000
```

Thread 1 adds ₹500, while Thread 2 subtracts ₹200.

If the operations interleave incorrectly, both threads may read the same initial value and write only their own result. The final value could become ₹1,500 or ₹800 instead of the correct ₹1,300.

The expected result in this example is:

```text
1,000 + 500 - 200 = 1,300
```

A **race condition** occurs when the program's result depends on the timing or order of concurrent operations.

To protect shared data, threads use synchronization mechanisms such as:

- Locks or mutexes
- Semaphores
- Condition variables
- Atomic operations

These synchronization topics are covered in a later lesson.

**English interview answer:** Threads within the same process share code, global data, the heap, and process resources. They do not share thread-specific state such as stack and registers. Shared memory simplifies communication but requires synchronization to prevent race conditions.

## 6. Quick Revision

| Topic | One-line meaning |
|---|---|
| Program | Passive instructions stored on disk |
| Process | A program currently in execution |
| Thread | An execution unit inside a process |
| PCB | Operating-system record containing process information |
| PID | Unique identifier assigned to a process |
| New | Process is being created |
| Ready | Process waits for CPU allocation |
| Running | CPU is executing the process |
| Waiting | Process waits for an event or resource |
| Terminated | Process has finished or been stopped |
| Context switch | CPU switches saved execution contexts |
| Shared memory | Threads access common process memory |
| Race condition | Result depends on concurrent execution timing |

### Final Interview Summary

- A process is an independent execution instance with its own address space.
- A thread is an execution unit inside a process.
- Threads share code, heap, global data, and process resources.
- Each thread maintains its own stack, register values, and program counter.
- The PCB stores process information used by the operating system.
- Process states describe the process lifecycle.
- Ready means waiting for CPU; Waiting means waiting for an event or resource.
- Context switching saves and restores execution state, so it has overhead.
- Shared memory improves communication but can cause race conditions without synchronization.
