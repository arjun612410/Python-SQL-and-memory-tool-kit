import threading
import time

counter = 0

def increment(n):
    global counter
    for _ in range(n):
        temp = counter
        temp += 1
        counter = temp

lock = threading.Lock()
def increment_with_lock(n):
    global counter

    for _ in range(n):
        with lock:
            counter += 1

def main():
    global counter
    start = time.perf_counter()
    threads = []

    for _ in range(4):
        thread = threading.Thread(target=increment, args=(10000000,))
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()
    
    end = time.perf_counter()
    print(f"Final Counter Without Lock: {counter}")
    print(f"Time taken: {end - start:.2f} seconds")

    counter = 0  # Reset counter for the next test
    start = time.perf_counter()
    threads = []

    for _ in range(4):
        thread = threading.Thread(target=increment_with_lock, args=(10000000,))
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()
    
    end = time.perf_counter()
    print(f"Final Counter With Lock: {counter}")
    print(f"Time taken: {end - start:.2f} seconds")

if __name__ == "__main__":
    main()