import signal, sys, time, os

running = True

def handler(signum, frame):
    global running
    running = False

signal.signal(signal.SIGINT, handler)
signal.signal(signal.SIGTERM, handler)

if __name__ == "__main__":
    print(f"Process ID: {os.getpid()}")

    while running:
        print("Working...")
        time.sleep(1)

    print("Bye! Cleaning up...")