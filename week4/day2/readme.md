# Week 4 - Day 2: CPU Scheduling

This guide explains the CPU scheduling concepts covered in this lesson:

1. CPU scheduling and the ready queue
2. Scheduler and dispatcher
3. FCFS scheduling
4. SJF and SRTF scheduling
5. Round Robin scheduling
6. Priority scheduling
7. Scheduling metrics
8. Comparison of scheduling algorithms

## 1. CPU Scheduling

Only one process or thread can execute on a CPU core at a particular instant. However, many processes may want CPU time at the same time.

For example, Chrome, VS Code, Spotify, a Python program and operating-system services may all be runnable on a computer.

**CPU scheduling** is the process of selecting a runnable process from the ready queue and allocating the CPU to it.

**Interview definition:**

> CPU scheduling selects a process from the ready queue and determines when it receives CPU execution time.

### 1.1 Why CPU Scheduling Is Needed

The CPU is a limited resource. Scheduling is required to:

- Share CPU time among multiple processes.
- Improve CPU utilization.
- Improve system throughput.
- Provide responsiveness in interactive systems.
- Apply process priorities.
- Reduce waiting time.

Example:

```text
CPU is free
Ready queue: P1, P2, P3

Scheduler must select P1, P2, or P3.
```

### 1.2 Ready Queue

A **ready queue** contains processes that are ready to execute but are waiting for CPU allocation.

Consider three processes:

| Process | CPU Burst Time |
|---|---:|
| P1 | 5 ms |
| P2 | 3 ms |
| P3 | 2 ms |

**CPU burst time** is the amount of time a process needs to execute on the CPU before it blocks or completes.

It is important to distinguish:

| Term | Meaning |
|---|---|
| Arrival time | When the process enters the ready state |
| Burst time | CPU execution time required by the process |
| Completion time | When the process finishes execution |

### 1.3 Scheduler vs. Dispatcher

The scheduler and dispatcher perform different tasks.

| Component | Responsibility |
|---|---|
| CPU scheduler | Chooses the next process or thread |
| Dispatcher | Transfers control of the CPU to the selected process |

When the scheduler selects P2:

1. The dispatcher saves the current execution context.
2. The dispatcher restores P2's execution context.
3. CPU control is given to P2.

The **dispatch latency** is the time required to stop one process and start another.

**Interview answer:**

> The scheduler selects the next process, while the dispatcher performs the context switch and starts the selected process.

## 2. FCFS - First Come, First Served

FCFS is a **non-preemptive** scheduling algorithm.

### 2.1 Definition

**FCFS** selects processes in the order they arrive in the ready queue.

It behaves like a FIFO queue:

```text
First arrival  →  First execution
Second arrival →  Second execution
Third arrival  →  Third execution
```

**Interview answer:**

> FCFS executes processes in arrival order. Once a process receives the CPU, it continues until it completes or blocks.

### 2.2 FCFS Example

| Process | Arrival Time | Burst Time |
|---|---:|---:|
| P1 | 0 ms | 5 ms |
| P2 | 1 ms | 3 ms |
| P3 | 2 ms | 1 ms |

Execution timeline:

```text
Time 0: P1 arrives and starts.
Time 1: P2 arrives and waits.
Time 2: P3 arrives and waits.
Time 5: P1 completes.
Time 5: P2 starts.
Time 8: P2 completes.
Time 8: P3 starts.
Time 9: P3 completes.
```

Gantt chart:

```text
| P1 |  P2  | P3 |
0    5      8    9
```

### 2.3 Convoy Effect

The convoy effect occurs when short processes wait behind a long process.

Consider:

| Process | Burst Time |
|---|---:|
| P1 | 20 ms |
| P2 | 2 ms |
| P3 | 1 ms |

```text
P1 (20 ms) → P2 (2 ms) → P3 (1 ms)
```

P2 and P3 must wait for P1 even though they require little CPU time.

**Interview answer:**

> The convoy effect occurs when a long process delays short processes in FCFS scheduling, causing an increase in average waiting time.

### 2.4 FCFS Advantages

- Simple to understand.
- Easy to implement using a FIFO queue.
- No starvation for finite CPU bursts because arrival order is respected.
- Useful as a basic batch-scheduling example.

### 2.5 FCFS Disadvantages

- A long process may delay short processes.
- Average waiting time can be poor.
- It is not suitable for systems that require fast interaction.
- It is non-preemptive, so newly arriving processes cannot replace the running process.

## 3. SJF - Shortest Job First

### 3.1 Definition

**SJF** is a scheduling algorithm that selects the process with the smallest CPU burst time.

Example:

| Process | Burst Time |
|---|---:|
| P1 | 8 ms |
| P2 | 3 ms |
| P3 | 2 ms |

Execution order:

```text
P3 → P2 → P1
```

**Interview answer:**

> SJF selects the available process with the shortest CPU burst time.

### 3.2 How SJF Works

1. The scheduler examines the processes in the ready queue.
2. It compares their CPU burst times.
3. It selects the process with the smallest burst.
4. In non-preemptive SJF, the selected process executes until completion or blocking.

### 3.3 Arrival Time Matters

A future process cannot be selected before it arrives.

Example:

| Process | Arrival Time | Burst Time |
|---|---:|---:|
| P1 | 0 ms | 5 ms |
| P2 | 1 ms | 3 ms |
| P3 | 2 ms | 1 ms |

At time 0, P1 is the only available process, so P1 executes.

After P1 completes at time 5:

```text
Available: P2 (3 ms), P3 (1 ms)
Next: P3
Execution order: P1 → P3 → P2
```

Gantt chart:

```text
| P1 | P3 | P2 |
0    5   6    9
```

### 3.4 Preemptive SJF - SRTF

SRTF stands for **Shortest Remaining Time First**.

With SRTF:

- The scheduler compares remaining CPU time.
- A newly arriving process can preempt the current process if its remaining burst is shorter than the current process's remaining time.

Example:

| Process | Arrival Time | Burst Time |
|---|---:|---:|
| P1 | 0 ms | 8 ms |
| P2 | 2 ms | 2 ms |

Timeline:

```text
Time 0–2: P1 runs.
Time 2: P2 arrives with remaining time 2 ms.
P1 has 6 ms remaining, so P2 preempts P1.
Time 2–4: P2 runs and completes.
Time 4–10: P1 resumes.
```

Gantt chart:

```text
| P1 | P2 | P1 |
0     2    4    10
```

### 3.5 SJF Advantages and Disadvantages

**Advantages:**

- Under standard assumptions, SJF gives minimum average waiting time when exact burst times are known.
- It reduces the convoy effect.

**Disadvantages:**

- Exact CPU burst time is difficult to know beforehand.
- Long processes may be repeatedly delayed.
- Preemptive SJF requires frequent remaining-time comparisons.

**Interview answer:**

> SJF minimizes average waiting time for known burst lengths, but it may cause starvation for long processes and depends on burst-time prediction.

## 4. Round Robin

Round Robin is a **preemptive** scheduling algorithm commonly used in time-sharing systems.

### 4.1 Definition

Round Robin assigns each process a fixed time slice called a **time quantum**.

If a process does not finish within the quantum:

1. The process is preempted.
2. It is moved to the end of the ready queue.
3. The next process receives the CPU.

**Interview answer:**

> Round Robin gives every process a fixed time quantum in cyclic order.

### 4.2 Time Quantum

A time quantum is the maximum CPU time a process receives in one turn.

Example:

```text
Time quantum = 2 ms
P1 burst = 5 ms
P1 receives: 2 ms + 2 ms + 1 ms
```

### 4.3 Complete Example

| Process | Arrival Time | Burst Time |
|---|---:|---:|
| P1 | 0 ms | 5 ms |
| P2 | 1 ms | 3 ms |
| P3 | 2 ms | 1 ms |

Time quantum = 2 ms.

Timeline:

```text
Time 0–2: P1 runs for 2 ms.
Remaining P1 = 3 ms.
Ready queue: P2, P3, P1

Time 2–4: P2 runs for 2 ms.
Remaining P2 = 1 ms.
Ready queue: P3, P1, P2

Time 4–5: P3 runs for 1 ms and completes.
Ready queue: P1, P2

Time 5–7: P1 runs for 2 ms.
Remaining P1 = 1 ms.
Ready queue: P2, P1

Time 7–8: P2 runs for 1 ms and completes.
Ready queue: P1

Time 8–9: P1 runs for 1 ms and completes.
```

Gantt chart:

```text
| P1 | P2 | P3 | P1 | P2 | P1 |
0    2    4    5    7    8    9
```

### 4.4 Effect of Time Quantum

#### Very Large Time Quantum

If the quantum is larger than most CPU bursts, processes finish before being preempted.

Result:

- Round Robin behaves similarly to FCFS.
- Responsiveness for short later-arriving processes may decrease.

#### Very Small Time Quantum

If the quantum is extremely small:

- Processes switch frequently.
- Context-switch overhead increases.
- Less CPU time is available for actual application instructions.

#### Reasonable Time Quantum

A practical quantum balances:

- Responsiveness
- Context-switch overhead
- Fair CPU allocation

### 4.5 Round Robin Advantages

- Fair CPU allocation.
- Good responsiveness for interactive tasks.
- Prevents indefinite starvation under standard ready-queue assumptions.
- Easy to explain and implement.

### 4.6 Round Robin Disadvantages

- Choosing an appropriate time quantum is difficult.
- Small quantum causes frequent context switches.
- Large quantum behaves like FCFS.
- A process may require several turns before it finishes.

**Interview answer:**

> Round Robin gives each process a fixed time quantum in cyclic order. It provides fairness and responsiveness but may introduce context-switch overhead.

## 5. Priority Scheduling

### 5.1 Definition

In **priority scheduling**, each process receives a priority value. The scheduler selects the process with the highest scheduling priority.

Example:

| Process | Burst Time | Priority |
|---|---:|---:|
| P1 | 5 ms | 3 |
| P2 | 2 ms | 1 |
| P3 | 4 ms | 2 |

Assume a smaller number means higher priority:

```text
P2 → P3 → P1
```

The convention must always be checked because some systems use larger numbers for higher priority.

**Interview answer:**

> Priority scheduling selects the runnable process with the highest assigned priority.

### 5.2 Preemptive and Non-Preemptive Priority Scheduling

#### Non-Preemptive Priority

The running process continues until it completes or blocks. A newly arriving high-priority process waits in the ready queue.

#### Preemptive Priority

A new high-priority process can preempt the running process.

Example:

```text
P1 is running with priority 5.
P2 arrives with priority 1.
P2 preempts P1.
```

### 5.3 Starvation

**Starvation** occurs when a process waits indefinitely because higher-priority processes continue receiving resources.

Example:

```text
Low-priority process P1 is waiting.
High-priority processes P2, P3, P4, and P5 continue arriving.

P1 may never receive the CPU.
```

**Interview answer:**

> Starvation occurs when a process is repeatedly prevented from receiving resources because competing processes have higher priority.

### 5.4 Aging

**Aging** gradually increases the priority of processes that have been waiting for a long time.

Example:

```text
Initial P1 priority: 10
After waiting:       8
Later:               5
Later:               2
```

Eventually, P1's priority becomes high enough for the scheduler to select it.

Aging prevents starvation by ensuring that waiting time affects priority.

### 5.5 Priority Scheduling vs. SJF

| Feature | SJF | Priority Scheduling |
|---|---|---|
| Selection factor | Shortest CPU burst | Assigned priority |
| Starvation risk | Long processes | Low-priority processes |
| Typical use | Batch optimization | Importance-based scheduling |

SJF can be viewed as a priority scheduling rule where shorter burst time receives higher priority.

## 6. Scheduling Metrics

Scheduling algorithms are compared using turnaround time, waiting time and response time.

### 6.1 Arrival Time

**Arrival time (AT)** is the time at which a process enters the ready queue.

Example:

```text
P1 arrival time = 2 ms
```

P1 enters the ready queue at time 2.

### 6.2 Burst Time

**Burst time (BT)** is the total CPU execution time required by a process.

Example:

```text
P1 burst time = 5 ms
```

P1 requires 5 ms of CPU execution.

### 6.3 Completion Time

**Completion time (CT)** is the time at which a process finishes.

Example:

```text
P1 starts at time 0 and finishes at time 5.
CT = 5 ms
```

### 6.4 Turnaround Time

**Turnaround time** is the total time spent in the system from arrival until completion.

Formula:

```text
Turnaround Time = Completion Time - Arrival Time
TAT = CT - AT
```

Example:

```text
AT = 2 ms
CT = 10 ms
TAT = 10 - 2 = 8 ms
```

Turnaround time includes CPU execution, waiting and other ready-queue delays.

### 6.5 Waiting Time

**Waiting time** is the total time a process spends waiting for CPU allocation.

For basic scheduling problems with a single CPU burst:

```text
Waiting Time = Turnaround Time - Burst Time
WT = TAT - BT
```

Example:

```text
TAT = 8 ms
BT = 5 ms
WT = 8 - 5 = 3 ms
```

For multiple bursts or preemptive execution, waiting time must be calculated from the complete timeline rather than this simplified formula.

### 6.6 Response Time

**Response time** is the time between process arrival and the first CPU allocation.

Formula:

```text
Response Time = First CPU Start Time - Arrival Time
RT = First CPU Start Time - AT
```

Example:

```text
AT = 2 ms
First CPU start = 5 ms
RT = 5 - 2 = 3 ms
```

Waiting time and response time are different:

| Metric | Meaning |
|---|---|
| Response time | Delay before the process receives CPU for the first time |
| Waiting time | Total time the process waits for CPU during its lifetime |

### 6.7 Complete Numerical Example

FCFS scheduling example:

| Process | AT | BT |
|---|---:|---:|
| P1 | 0 ms | 5 ms |
| P2 | 1 ms | 3 ms |
| P3 | 2 ms | 1 ms |

Gantt chart:

```text
| P1 | P2 | P3 |
0    5    8    9
```

Calculations:

| Process | AT | BT | CT | TAT | WT | RT |
|---|---:|---:|---:|---:|---:|---:|
| P1 | 0 | 5 | 5 | 5 | 0 | 0 |
| P2 | 1 | 3 | 8 | 7 | 4 | 4 |
| P3 | 2 | 1 | 9 | 7 | 6 | 6 |

P2:

```text
TAT = 8 - 1 = 7 ms
WT  = 7 - 3 = 4 ms
RT  = 5 - 1 = 4 ms
```

P3:

```text
TAT = 9 - 2 = 7 ms
WT  = 7 - 1 = 6 ms
RT  = 8 - 2 = 6 ms
```

Average waiting time:

```text
(0 + 4 + 6) / 3 = 10 / 3 = 3.33 ms
```

Average turnaround time:

```text
(5 + 7 + 7) / 3 = 19 / 3 = 6.33 ms
```

In this non-preemptive FCFS example, waiting time and response time are equal for each process because each process receives the CPU only once.

## 7. Comparison of Scheduling Algorithms

| Algorithm | Selection Rule | Preemptive? | Main Issue |
|---|---|---|---|
| FCFS | Order of arrival | No | Convoy effect |
| SJF | Shortest CPU burst | Usually non-preemptive | Burst prediction and starvation |
| SRTF | Shortest remaining time | Yes | Burst prediction and starvation |
| Round Robin | Fixed cyclic time quantum | Yes | Context-switch overhead |
| Priority | Highest priority | Either | Starvation |

### When to Use Each Algorithm

- **FCFS:** Simple batch systems or introductory scheduling models.
- **SJF:** When accurate burst estimates are available and minimum average waiting time is important.
- **SRTF:** When short jobs should preempt longer jobs.
- **Round Robin:** Interactive and time-sharing systems.
- **Priority scheduling:** When certain tasks require more importance.

## 8. Quick Revision

| Topic | One-line Meaning |
|---|---|
| CPU scheduling | Selecting a process for CPU allocation |
| Ready queue | Processes waiting for CPU |
| Scheduler | Chooses the next process |
| Dispatcher | Performs context switching and starts the chosen process |
| FCFS | Executes processes in arrival order |
| Convoy effect | Short processes are delayed behind a long process |
| SJF | Selects the shortest available CPU burst |
| SRTF | Selects the shortest remaining CPU time |
| Round Robin | Gives each process a fixed cyclic time quantum |
| Priority scheduling | Selects the process with the highest priority |
| Starvation | A process waits indefinitely |
| Aging | Gradually increases waiting process priority |
| Turnaround time | Total system time from arrival to completion |
| Waiting time | Total time spent waiting for CPU |
| Response time | Time until the first CPU allocation |
