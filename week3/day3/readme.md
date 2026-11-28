# Week 3 - Day 3: Asynchronous Programming with `asyncio`

This guide explains how `asyncio` is used to manage concurrent I/O operations. It covers the event loop, coroutines, `await`, tasks, futures, `asyncio.gather()`, and the difference between `asyncio.sleep()` and `time.sleep()`.

## 1. Why `asyncio` Is Needed

Consider a backend server processing three requests:

1. Fetch data from a database.
2. Call an external API.
3. Download a file.

These operations are mostly I/O-bound. The server spends significant time waiting for the database, API, or network.

In a sequential program, the next request usually does not start until the previous request finishes:

```text
Request 1 waits for the database
Request 2 waits for the API
Request 3 waits for the file
```

Threading can overlap this waiting, but Python also provides `asyncio`. It enables a single thread to manage many concurrent asynchronous tasks.

**Concurrency** means that multiple tasks make progress during overlapping periods. It does not require tasks to execute at the same instant.

**Parallelism** means that tasks execute literally at the same time on multiple CPU cores.

`asyncio` primarily provides concurrency. It does not provide CPU parallelism by itself.

**English interview answer:**

> `asyncio` is a Python library for asynchronous programming. It allows a single thread to manage multiple concurrent tasks, switching between them when an operation is waiting.

## 2. The Event Loop

The event loop is the central scheduler for `asyncio`. It manages tasks, runs tasks that are ready, and switches to another task when the current task is waiting.

For example, consider three tasks:

```text
Task 1: Fetch data from a database
Task 2: Fetch data from an API
Task 3: Read a file
```

The event loop follows a basic process:

1. Select a ready task.
2. Execute the task.
3. If the task reaches an `await`, pause it and return control to the event loop.
4. Execute another ready task.
5. Resume the paused task when its awaited operation completes.

This process continues until the relevant tasks finish.

You normally do not create or implement an event loop manually. `asyncio.run()` and `asyncio` APIs manage it for you.

**English interview answer:**

> The event loop is the central scheduler in `asyncio`. It executes ready tasks and switches between them when operations suspend.

## 3. Coroutines and `async def`

A normal function executes immediately when it is called:

```python
def greet():
    print("Hello")


greet()
```

An asynchronous function is defined with `async def`:

```python
async def greet():
    print("Hello")
```

Calling `greet()` does not execute its body immediately. It creates a coroutine object:

```python
async def greet():
    print("Hello")


result = greet()
print(result)
```

The last line may display a value similar to:

```text
<coroutine object greet at ...>
```

The coroutine object represents work that can later be executed.

| Term | Meaning |
|---|---|
| Coroutine function | A function defined with `async def` |
| Coroutine object | An object created by calling a coroutine function |

**English interview answer:**

> A coroutine function is defined using `async def`. Calling it creates a coroutine object that represents an asynchronous operation.

## 4. `asyncio.run()`

`asyncio.run()` is the normal entry point for a standalone `asyncio` program:

```python
import asyncio


async def main():
    print("Hello from asyncio")


asyncio.run(main())
```

When `asyncio.run(main())` is called:

1. `main()` creates a coroutine object.
2. `asyncio.run()` creates and manages an event loop.
3. The event loop executes `main()`.
4. The event loop closes after the coroutine completes.

Do not normally call `asyncio.run()` from code that already has a running event loop, such as a Jupyter environment.

**English interview answer:**

> `asyncio.run()` is the high-level entry point for executing an asynchronous coroutine. It creates an event loop, runs the coroutine until completion, and closes the loop.

## 5. `await`

`await` pauses the current coroutine until the awaited asynchronous operation completes. It allows the event loop to run other tasks during the waiting period.

```python
import asyncio


async def get_data():
    print("Fetching data...")
    await asyncio.sleep(2)
    print("Data received!")


asyncio.run(get_data())
```

`await` does not stop the entire Python process. It suspends only the current coroutine.

`await` can normally be used only inside a coroutine:

```python
async def main():
    await get_data()
```

This is invalid in a normal function:

```python
def main():
    await get_data()  # SyntaxError
```

**English interview answer:**

> `await` pauses the current coroutine until the awaited operation completes. The event loop can execute other ready tasks while the coroutine is waiting.

## 6. Tasks and `asyncio.create_task()`

A coroutine and a task are different concepts.

A coroutine represents asynchronous work:

```python
async def download(name):
    print(f"{name}: Download started")
    await asyncio.sleep(2)
    print(f"{name}: Download complete")
```

Calling `download("File 1")` creates a coroutine object. It does not automatically schedule that object to run in the background.

`asyncio.create_task()` schedules a coroutine on the event loop:

```python
import asyncio


async def download(name):
    print(f"{name}: Download started")
    await asyncio.sleep(2)
    print(f"{name}: Download complete")


async def main():
    task1 = asyncio.create_task(download("File 1"))
    task2 = asyncio.create_task(download("File 2"))

    await task1
    await task2


asyncio.run(main())
```

Both tasks can overlap their two-second waits, so the total time is approximately two seconds rather than four seconds.

| Coroutine | Task |
|---|---|
| Represents asynchronous work | Wraps and schedules a coroutine |
| May not be scheduled yet | Managed by the event loop |
| Created by calling an `async def` function | Created with `asyncio.create_task()` |

Always retain and await or otherwise manage created tasks. A task that is not awaited may not complete before the program exits.

**English interview answer:**

> A coroutine represents an asynchronous operation, while a task wraps a coroutine and schedules it on the event loop so it can run concurrently with other tasks.

## 7. Futures

A future represents a result that may become available in the future. It can be:

- Pending, while the operation is incomplete.
- Completed with a result.
- Completed with an exception.

A real-life analogy is a food order:

1. The order is placed.
2. The final result is not available immediately.
3. The status becomes preparing or out for delivery.
4. The order is eventually delivered or marked unsuccessful.

In `asyncio`, a future represents the eventual result or exception of an asynchronous operation.

A task is a specialized future. It wraps a coroutine and is scheduled on the event loop:

```python
task = asyncio.create_task(download("File 1"))
await task
```

You do not normally need to create `asyncio.Future()` manually when beginning with `asyncio`. It is important to understand that tasks and futures represent work whose result may arrive later.

**English interview answer:**

> A future represents an asynchronous result that may become available later. A task is a specialized future that wraps and schedules a coroutine.

## 8. `asyncio.gather()`

`asyncio.gather()` schedules multiple awaitables and waits until all of them complete.

Sequential code takes approximately six seconds for three two-second requests:

```python
import asyncio
import time


async def fetch_data(number):
    print(f"Starting request {number}")
    await asyncio.sleep(2)
    print(f"Finished request {number}")
    return f"Data {number}"


async def main():
    start = time.perf_counter()

    result1 = await fetch_data(1)
    result2 = await fetch_data(2)
    result3 = await fetch_data(3)

    print(result1, result2, result3)
    print("Time:", time.perf_counter() - start)


asyncio.run(main())
```

Using `gather()` allows the waiting periods to overlap:

```python
import asyncio
import time


async def fetch_data(number):
    print(f"Starting request {number}")
    await asyncio.sleep(2)
    print(f"Finished request {number}")
    return f"Data {number}"


async def main():
    start = time.perf_counter()

    results = await asyncio.gather(
        fetch_data(1),
        fetch_data(2),
        fetch_data(3),
    )

    print(results)
    print("Time:", time.perf_counter() - start)


asyncio.run(main())
```

The result is a list in input order:

```python
["Data 1", "Data 2", "Data 3"]
```

The returned list follows the order of the supplied awaitables, not necessarily their completion order.

**`create_task()` vs. `gather()`**

| `create_task()` | `asyncio.gather()` |
|---|---|
| Schedules one coroutine | Schedules and coordinates multiple awaitables |
| Returns a task object | Returns a list of results after all tasks complete |
| Useful for individual task management | Convenient for managing a group of operations |

**English interview answer:**

> `asyncio.gather()` runs multiple awaitables concurrently and waits for all of them. It returns results in the same order as the supplied awaitables.

## 9. `asyncio.sleep()` vs. `time.sleep()`

Both functions introduce a delay, but they behave differently.

`time.sleep()` blocks the current thread:

```python
import time

time.sleep(2)
```

If it is called inside an async function, it can block the event loop. Other tasks cannot execute while the thread is blocked.

`asyncio.sleep()` suspends only the current coroutine:

```python
await asyncio.sleep(2)
```

The event loop can run other ready tasks during this suspension.

Incorrect approach:

```python
import asyncio
import time


async def task1():
    print("Task 1 started")
    time.sleep(2)
    print("Task 1 finished")


async def task2():
    print("Task 2 started")
    await asyncio.sleep(1)
    print("Task 2 finished")


async def main():
    await asyncio.gather(task1(), task2())


asyncio.run(main())
```

Here, `time.sleep(2)` blocks the event loop, so task 2 cannot make progress during those two seconds.

Correct approach:

```python
async def task1():
    print("Task 1 started")
    await asyncio.sleep(2)
    print("Task 1 finished")


async def task2():
    print("Task 2 started")
    await asyncio.sleep(1)
    print("Task 2 finished")


async def main():
    await asyncio.gather(task1(), task2())
```

| `time.sleep()` | `asyncio.sleep()` |
|---|---|
| Blocks the thread | Suspends the coroutine |
| Freezes the event loop when called on its thread | Allows the event loop to run other tasks |
| Synchronous operation | Asynchronous operation |

**English interview answer:**

> `time.sleep()` blocks the current thread and can freeze the event loop. `asyncio.sleep()` suspends only the current coroutine and allows the event loop to execute other tasks.

If an unavoidable blocking function must be used, it can be delegated to a separate thread with `asyncio.to_thread()`. This prevents the blocking operation from directly freezing the event loop.

## 10. Connecting the Concepts

The following example combines tasks, futures, awaiting, gathering, and timing:

```python
import asyncio
import time


async def fetch_data(user_id):
    print(f"Fetching user {user_id}...")
    await asyncio.sleep(2)
    print(f"User {user_id} fetched!")
    return f"User data {user_id}"


async def main():
    start = time.perf_counter()

    task1 = asyncio.create_task(fetch_data(1))
    task2 = asyncio.create_task(fetch_data(2))
    task3 = asyncio.create_task(fetch_data(3))

    results = await asyncio.gather(task1, task2, task3)

    print("Results:", results)
    print("Total time:", time.perf_counter() - start)


asyncio.run(main())
```

Expected behavior:

```text
Fetching user 1...
Fetching user 2...
Fetching user 3...
User 1 fetched!
User 2 fetched!
User 3 fetched!
Results: ['User data 1', 'User data 2', 'User data 3']
Total time: approximately 2 seconds
```

The three waits overlap. Sequential execution would take approximately six seconds.

## 11. `asyncio` vs. Threading vs. Multiprocessing

| Feature | Threading | Multiprocessing | `asyncio` |
|---|---|---|---|
| Execution unit | Threads | Processes | Coroutines and tasks |
| Memory | Shared within a process | Separate process memory | Same process |
| CPU parallelism | Limited for pure Python bytecode by the GIL | Yes, across CPU cores | No parallelism by itself |
| Best suited for | I/O-bound work | CPU-bound Python work | Many concurrent I/O operations |
| Switching | Operating system thread scheduling | Operating system process scheduling | Event loop switching at `await` |

Examples:

- Download 100 files: use threading or `asyncio`.
- Perform heavy image-processing calculations: use multiprocessing or optimized native code.
- Manage database and API waits in FastAPI: use `asyncio` with genuinely asynchronous libraries.

An async function does not make a blocking database or network call non-blocking. The library must provide an async implementation, or the blocking call must be moved to a separate thread.

## Quick Recap

- `asyncio` manages concurrent asynchronous I/O tasks.
- The event loop schedules tasks and switches at `await`.
- `async def` defines a coroutine function.
- Calling a coroutine function creates a coroutine object.
- `asyncio.run()` is the standalone entry point for an asynchronous program.
- `await` pauses the current coroutine and gives control to the event loop.
- `asyncio.create_task()` schedules a coroutine as a task.
- A task is a specialized future representing eventual completion or an exception.
- `asyncio.gather()` waits for multiple awaitables and preserves input order in its result list.
- `time.sleep()` blocks a thread; `asyncio.sleep()` suspends a coroutine.
- Use `asyncio` or threading for many I/O-bound operations and multiprocessing for CPU-bound Python work.