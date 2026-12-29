from collections import Counter
import time

start = time.perf_counter()

ip_count = Counter()

with open("access.log", "r") as f:
    for line in f:
        ip = line.split()[1]
        ip_count[ip] += 1

result = ip_count.most_common(5)

end = time.perf_counter()

print(result)
print(f"Execution time: {end - start:.6f} seconds")