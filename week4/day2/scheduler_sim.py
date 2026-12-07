from collections import deque

processes = [
    {"name": "P1", "burst": 5},
    {"name": "P2", "burst": 3},
    {"name": "P3", "burst": 8}
]

def fcfs(processes):
    time = 0
    waiting_times = []
    turnaround_times = []
    gantt = []
    for process in processes:
        name = process['name']
        burst = process['burst']

        start = time
        waiting = time

        time += burst
        completion = time
        turnaround = completion

        waiting_times.append(waiting)
        turnaround_times.append(turnaround)
        gantt.append((name, start, completion))

    avg_waiting = sum(waiting_times) / len(waiting_times)
    avg_turnaround = sum(turnaround_times) / len(turnaround_times)

    return gantt, waiting_times, turnaround_times, avg_waiting, avg_turnaround

result = fcfs(processes)

gantt, waiting_times, turnaround_times, avg_waiting, avg_turnaround = result

print("FCFS Scheduling")
print("Gantt Chart:", gantt)
print("Waiting Times:", waiting_times)
print("Turnaround Times:", turnaround_times)
print("Average Waiting Time:", avg_waiting)
print("Average Turnaround Time:", avg_turnaround)


def round_robin(processes, quantum):
    queue = deque()

    time = 0
    finish = {}
    gantt = []
    original_bursts = {}

    for process in processes:
        name = process['name']
        burst = process['burst']

        original_bursts[name] = burst
        queue.append((name, burst))

    while queue:
        name, remaining = queue.popleft()

        start = time
        run = min(quantum, remaining)

        time += run
        remaining -= run

        gantt.append((name, start, time))

        if remaining > 0:
            queue.append((name, remaining))
        else:
            finish[name] = time

    turnaround_times = []
    waiting_times = []

    for process in processes:
        name = process["name"]

        turnaround = finish[name]
        waiting = turnaround - original_bursts[name]

        turnaround_times.append(turnaround)
        waiting_times.append(waiting)

    avg_waiting = sum(waiting_times) / len(waiting_times)
    avg_turnaround = sum(turnaround_times) / len(turnaround_times)

    return gantt, waiting_times, turnaround_times, avg_waiting, avg_turnaround


print("\nRound Robin Scheduling")

result = round_robin(processes, 2)

gantt, waiting_times, turnaround_times, avg_waiting, avg_turnaround = result

print("Gantt Chart:", gantt)
print("Waiting Times:", waiting_times)
print("Turnaround Times:", turnaround_times)
print("Average Waiting Time:", avg_waiting)
print("Average Turnaround Time:", avg_turnaround)

print("\nReadable Gantt Chart:")

for name, start, end in gantt:
    print(f"{name} ({start}-{end})", end=" | ")