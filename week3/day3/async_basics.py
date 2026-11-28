# Practice 1 : gather vs sequential 
import asyncio
import time

async def fetch(i):
    await asyncio.sleep(1)
    return i

# Sequential execution
async def sequential_execution():
    start = time.perf_counter()
    for i in range(10):
        await fetch(i)
    end = time.perf_counter()
    print(f"Sequential execution time: {end - start}")

asyncio.run(sequential_execution())

# Gather execution
async def gather_execution():
    start = time.perf_counter()
    await asyncio.gather(*(fetch(i) for i in range(10)))
    end = time.perf_counter()
    print(f"Gather execution time: {end - start}")

asyncio.run(gather_execution())

# Practice 2 : Timeout
async def timeout():
    try:
        await asyncio.wait_for(fetch(0), timeout=2)
        print("Fetch completed within timeout.")
    except asyncio.TimeoutError:
        print("Timeout occurred!")

asyncio.run(timeout())

async def fetch_with_timeout(i):
    await asyncio.sleep(i)
    return i

async def gather_timeout():
    try:
        await asyncio.wait_for(asyncio.gather(*(fetch_with_timeout(i) for i in range(10))), timeout=5)
        print("Gather completed within timeout.")
    except asyncio.TimeoutError:
        print("Timeout occurred during gather!")    

asyncio.run(gather_timeout())

# Practice 3 : Fixing Blocking Bug
async def bad_fetch(i):
    time.sleep(1)  # This is a blocking call
    return i

async def gather_bad_fetch():
    start = time.perf_counter()
    await asyncio.gather(*(bad_fetch(i) for i in range(10)))
    end = time.perf_counter()
    print(f"Gather with blocking call execution time: {end - start}")

asyncio.run(gather_bad_fetch())