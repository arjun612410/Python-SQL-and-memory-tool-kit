# Week 3 - Day 4: Advanced `asyncio`

This guide explains the practical concepts for coordinating asynchronous tasks:

1. Handling exceptions with `asyncio.gather()`
2. Cancelling tasks
3. Producer-consumer workflows with `asyncio.Queue`
4. Limiting concurrency with `asyncio.Semaphore`
5. Avoiding blocking calls inside async code
6. Combining these concepts in one system

## 1. `asyncio.gather()` and `return_exceptions`

`asyncio.gather()` schedules multiple awaitables concurrently and waits for all of them.

By default, `return_exceptions=False`. If a submitted task raises an exception, `gather()` propagates the first exception to the caller:

```python
import asyncio


async def task1():
    await asyncio.sleep(1)
    return "Task 1 succeeded"


async def task2():
    await asyncio.sleep(2)
    raise ValueError("Something went wrong")


async def task3():
    await asyncio.sleep(3)
    return "Task 3 succeeded"


async def main():
    await asyncio.gather(task1(), task2(), task3())


asyncio.run(main())
```

This raises `ValueError` in `main()`. It does not automatically cancel every other submitted task. Other tasks may continue running and complete.

Set `return_exceptions=True` when the caller needs both successful results and exceptions:

```python
import asyncio


async def task1():
    await asyncio.sleep(1)
    return "Task 1 succeeded"


async def task2():
    await asyncio.sleep(2)
    raise ValueError("Something went wrong")


async def task3():
    await asyncio.sleep(3)
    return "Task 3 succeeded"


async def main():
    results = await asyncio.gather(
        task1(),
        task2(),
        task3(),
        return_exceptions=True,
    )

    for result in results:
        if isinstance(result, Exception):
            print("Failure:", result)
        else:
            print("Success:", result)


asyncio.run(main())
```

Conceptual output:

```text
Success: Task 1 succeeded
Failure: Something went wrong
Success: Task 3 succeeded
```

This option collects exceptions as result-list elements. It does not fix or silently ignore them. Application code should still inspect and handle them.

**English interview explanation:**

> `return_exceptions=True` makes `asyncio.gather()` collect exceptions as individual results instead of propagating the first exception. It is useful when independent tasks can finish successfully or fail separately.

### Real-world example

```python
import asyncio


async def fetch_website(url):
    await asyncio.sleep(1)

    if "bad" in url:
        raise ConnectionError(f"{url} is unavailable")

    return f"Data from {url}"


async def main():
    urls = ["site1.com", "bad-site.com", "site3.com"]
    results = await asyncio.gather(
        *(fetch_website(url) for url in urls),
        return_exceptions=True,
    )

    for url, result in zip(urls, results):
        if isinstance(result, Exception):
            print(f"{url}: failed ({result})")
        else:
            print(f"{url}: {result}")


asyncio.run(main())
```

## 2. Task Cancellation

Calling `task.cancel()` requests cancellation. Python then raises `asyncio.CancelledError` in the task at an appropriate suspension point, such as `await asyncio.sleep(...)`.

```python
import asyncio


async def download_file():
    try:
        print("Download started")
        await asyncio.sleep(10)
        print("Download completed")
    except asyncio.CancelledError:
        print("Download cancelled")
        raise


async def main():
    task = asyncio.create_task(download_file())
    await asyncio.sleep(2)

    task.cancel()

    try:
        await task
    except asyncio.CancelledError:
        print("Task stopped successfully")


asyncio.run(main())
```

Expected output:

```text
Download started
Download cancelled
Task stopped successfully
```

Cancellation is cooperative. `task.cancel()` does not destroy a coroutine immediately. The coroutine receives `CancelledError` and gets an opportunity to perform cleanup.

`CancelledError` inherits from `BaseException` in modern Python, not `Exception`. Therefore, `except Exception:` does not normally catch it.

After cleanup, cancellation should usually be propagated with `raise`. Swallowing it can leave an application or test runner unaware that the task was cancelled.

Common cancellation use cases include:

- Cancelling a file download
- Timing out an HTTP request
- Stopping work during server shutdown
- Cancelling an old search when a new search starts
- Stopping an abandoned background operation

**English interview explanation:**

> Task cancellation in `asyncio` is cooperative. Calling `cancel()` requests cancellation, and the task receives `CancelledError` at a suspension point. The coroutine can clean up and should generally propagate the cancellation.

## 3. `asyncio.Queue`: Producer-Consumer Pattern

An `asyncio.Queue` is an asynchronous FIFO queue. A producer adds items, and one or more consumers remove and process those items.

```python
import asyncio


async def producer(queue):
    for i in range(5):
        item = f"File {i}"
        await queue.put(item)
        print("Produced:", item)

    # Sentinel: signal that no more items will arrive.
    await queue.put(None)


async def consumer(queue):
    while True:
        item = await queue.get()

        try:
            if item is None:
                break

            print("Processing:", item)
            await asyncio.sleep(1)
            print("Completed:", item)
        finally:
            queue.task_done()


async def main():
    queue = asyncio.Queue()

    producer_task = asyncio.create_task(producer(queue))
    consumer_task = asyncio.create_task(consumer(queue))

    await producer_task
    await queue.join()
    await consumer_task


asyncio.run(main())
```

Important queue operations:

| Method | Purpose |
|---|---|
| `await queue.put(item)` | Add an item |
| `await queue.get()` | Remove and return an item |
| `queue.task_done()` | Mark a retrieved item as processed |
| `await queue.join()` | Wait until every unfinished item has been marked done |
| `queue.qsize()` | Return the approximate number of queued items |

For a bounded queue:

```python
queue = asyncio.Queue(maxsize=10)
```

`put()` waits when the queue is full, providing backpressure. `get()` waits when the queue is empty.

`queue.join()` is based on unfinished work, not merely queue emptiness. Call `task_done()` exactly once for every item returned by `get()`, including sentinel handling if the sentinel is counted. Otherwise, `join()` can wait indefinitely.

Common uses include background job processing, image pipelines, web scraping, log processing, and message processing.

**English interview explanation:**

> `asyncio.Queue` coordinates producers and consumers in an asynchronous FIFO workflow. Producers call `put()`, consumers call `get()`, and `task_done()` plus `join()` track completed work.

## 4. `asyncio.Semaphore`: Limiting Concurrency

A semaphore limits how many coroutines can enter a protected section at the same time.

```python
import asyncio


async def fetch_data(user_id, semaphore):
    async with semaphore:
        print("Started:", user_id)
        await asyncio.sleep(2)
        print("Finished:", user_id)


async def main():
    semaphore = asyncio.Semaphore(3)
    tasks = [fetch_data(i, semaphore) for i in range(10)]
    await asyncio.gather(*tasks)


asyncio.run(main())
```

`asyncio.Semaphore(3)` allows a maximum of three tasks in the `async with semaphore` block. The tenth task is part of the same work list, but it must wait for a slot.

When the block exits, the semaphore releases its slot automatically. Slots become available as tasks finish, rather than waiting for fixed batches.

Useful examples include:

- Limiting API or web requests
- Limiting database connections
- Limiting file-processing operations
- Limiting network connections
- Protecting a limited external service

### Semaphore vs. Queue

| Semaphore | Queue |
|---|---|
| Limits simultaneous access | Stores and distributes work |
| Controls how many tasks enter a section | Controls which item a consumer processes next |
| Protects resource usage | Coordinates producers and consumers |

### Semaphore vs. Lock

An `asyncio.Lock()` allows only one task to enter a protected section.

```python
lock = asyncio.Lock()
```

A semaphore allows a configurable number:

```python
semaphore = asyncio.Semaphore(5)
```

**English interview explanation:**

> An `asyncio.Semaphore` restricts the number of coroutines that can access a resource or code section concurrently. It is useful for API limits and other finite resources.

## 5. Blocking Calls Inside Async Code

An async coroutine is still executing on a thread. A blocking call stops that thread and therefore stops the event loop from making progress.

This is incorrect:

```python
import asyncio
import time


async def task1():
    print("Task 1 started")
    time.sleep(3)
    print("Task 1 finished")


async def task2():
    print("Task 2 started")
    await asyncio.sleep(1)
    print("Task 2 finished")


async def main():
    await asyncio.gather(task1(), task2())


asyncio.run(main())
```

`time.sleep(3)` blocks the event loop thread for three seconds. Task 2 cannot start or resume during that time.

Use `asyncio.sleep()` for asynchronous waiting:

```python
async def task1():
    print("Task 1 started")
    await asyncio.sleep(3)
    print("Task 1 finished")
```

If a library provides only a synchronous blocking function, move that function to a worker thread with `asyncio.to_thread()`:

```python
import asyncio
import time


def blocking_function():
    print("Blocking work started")
    time.sleep(3)
    print("Blocking work completed")


async def main():
    await asyncio.gather(
        asyncio.to_thread(blocking_function),
        asyncio.sleep(1),
    )


asyncio.run(main())
```

`asyncio.to_thread()` is generally useful for blocking I/O or legacy synchronous libraries. CPU-heavy pure-Python work is better handled with multiprocessing because it can use multiple process cores.

**English interview explanation:**

> A blocking call inside an async coroutine blocks the event loop thread. Use an async API or `await asyncio.sleep()` for waiting. Offload unavoidable blocking I/O with `asyncio.to_thread()`.

## 6. Connecting the Concepts

Consider an image-processing backend:

1. A producer adds uploaded image jobs to an `asyncio.Queue`.
2. Multiple consumers retrieve jobs from the queue.
3. A semaphore permits only ten image-processing operations at once.
4. `gather()` coordinates the consumer or worker tasks.
5. `return_exceptions=True` collects failures from independent jobs.
6. Task cancellation stops abandoned work and allows cleanup.
7. Blocking I/O functions run in threads rather than freezing the event loop.

Conceptual worker design:

```python
import asyncio


async def process_image(job, semaphore):
    async with semaphore:
        try:
            await asyncio.sleep(1)  # Simulated image processing
            return f"{job} processed"
        except asyncio.CancelledError:
            print(f"{job} cancelled")
            raise


async def consumer(queue, semaphore):
    while True:
        job = await queue.get()

        try:
            if job is None:
                break

            await process_image(job, semaphore)
        finally:
            queue.task_done()


async def main():
    queue = asyncio.Queue()
    semaphore = asyncio.Semaphore(10)

    for i in range(100):
        await queue.put(f"Image {i}")

    await queue.put(None)
    await queue.put(None)

    results = await asyncio.gather(
        consumer(queue, semaphore),
        consumer(queue, semaphore),
        return_exceptions=True,
    )

    await queue.join()
    print(results)


asyncio.run(main())
```

This example demonstrates the architecture, although a real implementation should use one worker loop per consumer and a separate collection of processed jobs for a queue containing more than two consumers.

## Quick Recap

- `asyncio.gather()` waits for multiple awaitables and preserves input order.
- `return_exceptions=True` converts task exceptions into result-list elements.
- `task.cancel()` requests cooperative cancellation.
- Catch `CancelledError`, perform cleanup, and generally re-raise it.
- `asyncio.Queue` supports asynchronous producer-consumer workflows.
- `queue.task_done()` marks processing complete, while `queue.join()` waits for unfinished work.
- `asyncio.Semaphore` limits concurrent access to a resource.
- `asyncio.Lock()` is a one-owner lock; a semaphore can allow multiple owners.
- `time.sleep()` blocks the event loop thread; `asyncio.sleep()` suspends a coroutine.
- Use `asyncio.to_thread()` for an unavoidable blocking I/O call.