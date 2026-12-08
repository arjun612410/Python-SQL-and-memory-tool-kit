import threading
import time

class BoundedBuffer:
    def __init__(self, maxsize=5):
        self.list = []
        self.maxsize = maxsize
        self.cond = threading.Condition()

    def put(self, item):
        with self.cond:
            while len(self.list) == self.maxsize:
                print("Buffer full: Producer waiting")
                self.cond.wait()
            self.list.append(item)
            assert len(self.list) <= self.maxsize
            self.cond.notify()

    def get(self):
        with self.cond:
            while len(self.list) == 0:
                print("Buffer empty: Consumer waiting")
                self.cond.wait()
            item = self.list.pop(0)
            self.cond.notify()
            return item

def producer(buffer, n, producer_id):
    count_producer = 0

    for i in range(n):
        item = f"P{producer_id}-{i}"
        buffer.put(item)
        count_producer += 1
        print(f"Produced: {item}")
        time.sleep(0.1)

    print(f"Producer {producer_id} produced {count_producer} items.")

def consumer(buffer, consumer_id):
    count_consumer = 0

    while True:
        item = buffer.get()

        if item is None:
            break

        time.sleep(0.05)
        count_consumer += 1
        print(f"Consumer {consumer_id} consumed: {item}")

    print(f"Consumer {consumer_id} consumed {count_consumer} items.")

def main():
    buffer = BoundedBuffer(maxsize=5)

    producers = [
        threading.Thread(target=producer, args=(buffer, 20, 1)),
        threading.Thread(target=producer, args=(buffer, 20, 2))
    ]

    consumers = [
        threading.Thread(target=consumer, args=(buffer, 1)),
        threading.Thread(target=consumer, args=(buffer, 2))
    ]

    for thread in producers + consumers:
        thread.start()

    for thread in producers:
        thread.join()

    buffer.put(None)
    buffer.put(None)

    for thread in consumers:
        thread.join()

if __name__ == "__main__":
    main()