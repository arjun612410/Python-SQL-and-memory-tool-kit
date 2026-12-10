from multiprocessing import Process, Pipe
import time

def child_process(conn):
    for i in range(5):
        print("Child is waiting for message...")
        message = conn.recv()
        print(f"Child process received: {message}")
        reply = f"Reply {i+1} from child process"
        conn.send(reply)
    conn.close()

if __name__ == "__main__":
    parent_conn, child_conn = Pipe()

    p = Process(target=child_process, args=(child_conn,))
    p.start()

    for i in range(5):
        print("Parent will send message after 3 seconds...")
        time.sleep(3)

        parent_conn.send(f"Hello {i+1} from parent process!")

        message = parent_conn.recv()
        print(f"Parent process received: {message}")

    p.join()