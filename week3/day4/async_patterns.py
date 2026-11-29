# Practice 1 : Producer/Consumer Pattern with asyncio.Queue
import asyncio
import time

async def Producer(queue):
    for i in range(20):
        await asyncio.sleep(0.05)
        await queue.put(i)
        print(f'Produced {i}')

async def Consumer(queue, consumer_id, processed_count):
    while True:
        item = await queue.get()
        try:
            if item is None:
                break
            print(f"Processing Consumer {consumer_id}: {item}")
            await asyncio.sleep(0.05)
            print("Completed:", item)
            processed_count[0] += 1
        finally:
            queue.task_done()

async def main():
    queue = asyncio.Queue(maxsize=5)

    producer = asyncio.create_task(Producer(queue))
    consumers = []
    processed_count = [0]
    for i in range(3):
        consumers.append(asyncio.create_task(Consumer(queue, i, processed_count)))

    await producer 
    await queue.join()
    for consumer in consumers:
        consumer.cancel()
    await asyncio.gather(*consumers,return_exceptions=True)
    print("Final processed count:", processed_count[0])

asyncio.run(main())

# Practice 2 : Concurrency Limit with Semaphore
async def fetch(i, semaphore, active, max_active):
    async with semaphore:
        active[0] += 1
        try:
            max_active[0] = max(max_active[0], active[0])
            await asyncio.sleep(1)
        finally:
            active[0] -= 1
    

async def main():
    semaphore = asyncio.Semaphore(10)
    active = [0]
    max_active = [0]
    start = time.perf_counter()

    tasks = [fetch(i, semaphore, active, max_active) for i in range(100)]

    await asyncio.gather(*tasks)
    end = time.perf_counter()
    print(f"Total Time: {end - start:.2f} seconds")
    print(f"Max Active is {max_active[0]}")

asyncio.run(main())

# Practice 3 : Errors
async def fetch_data(i):
    try:
        if i != 3 and i != 7:
            await asyncio.sleep(0.5)
            return i
        else:
            raise ValueError("Boom")

    finally:
        print(f"Execution Completed: {i}")


async def main():
    tasks = [fetch_data(i) for i in range(10)]

    try:
        results = await asyncio.gather(*tasks, return_exceptions=True)
        for result in results:
            if isinstance(result, Exception):
                print("Exception: ", result)
            else:
                print("Results:", result)

    except Exception as e:
        print("Exception caught:", e)


asyncio.run(main())