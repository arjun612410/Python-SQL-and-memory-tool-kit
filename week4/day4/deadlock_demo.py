import threading
import time

lock_a = threading.Lock()
lock_b = threading.Lock()

def thread1():
    with lock_a:
        print("Thread 1 acquired lock A")
        time.sleep(0.5)      
        with lock_b:
            print("Thread 1 acquired lock B")

def thread2():
    with lock_a: 
        print("Thread 2 acquired lock A")
        time.sleep(0.5)
        with lock_b:
            print("Thread 2 acquired lock B")          
    
t1 = threading.Thread(target=thread1, daemon=True)
t2 = threading.Thread(target=thread2, daemon=True)

t1.start()
t2.start()

t1.join(timeout=3)
t2.join(timeout=3)

if t1.is_alive() or t2.is_alive():
    print("Deadlock detected! Threads are still running.") 

# This code solves a classis deadlock problem by acquiring the locks in the same order in both threads. If we change the order of lock acquisition in thread2 to acquire lock_b first, it will cause a deadlock situation where both threads are waiting for each other to release the locks.