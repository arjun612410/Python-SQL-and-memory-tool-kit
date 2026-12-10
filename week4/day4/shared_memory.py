from multiprocessing import Process, Value

def increment(counter):
    for _ in range(10000):
        with counter.get_lock():
            counter.value += 1

if __name__ == "__main__":
    counter = Value('i', 0)  

    processes = []

    for _ in range(4):
        process = Process(target=increment, args=(counter,))
        process.start()
        processes.append(process)

    for p in processes:
        p.join()

    print("Final counter:", counter.value)