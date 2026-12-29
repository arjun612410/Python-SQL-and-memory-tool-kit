import random
import datetime

ips = [
    "192.168.1.1", "192.168.1.2", "192.168.1.3", "192.168.1.4", "192.168.1.5",
    "192.168.1.6", "192.168.1.7", "192.168.1.8", "192.168.1.9", "192.168.1.10",
    "10.0.0.1", "10.0.0.2", "10.0.0.3", "10.0.0.4", "10.0.0.5",
    "10.0.0.6", "10.0.0.7", "10.0.0.8", "10.0.0.9", "10.0.0.10",
    "172.16.0.1", "172.16.0.2", "172.16.0.3", "172.16.0.4", "172.16.0.5",
    "172.16.0.6", "172.16.0.7", "172.16.0.8", "172.16.0.9", "172.16.0.10"
]

urls = [
    "/api/reports",
    "/logs/log",
    "/server/socket",
    "/client/socket",
    "/assets/image"
]

status_codes = [200, 404, 500, 503]
weights = [85, 10, 4, 1]

start_time = datetime.datetime(2026, 12, 26, 0, 0, 0)

with open("access.log", "w") as f:
    for i in range(10000):
        ip = random.choice(ips)
        url = random.choice(urls)
        status = random.choices(status_codes,weights=weights)[0]

        if url == "/api/reports":
            response_time = random.uniform(1.0, 2.0)
        else:
            response_time = random.uniform(0.01, 0.5)

        timestamp = start_time + datetime.timedelta(seconds=random.randint(0, 86399))
        timestamp = timestamp.strftime("%Y-%m-%dT%H:%M:%S")

        f.write(f"{timestamp} {ip} {url} {status} {response_time:.3f}\n")


# WSL Commands 
# 1. Top 5 IP addresses : awk '{print $2}' access.log | sort | uniq -c | sort -nr | head -5
# 2. Error Count Per Hour : awk '$4 >= 500 {print $1}' access.log | cut -c1-13 | sort | uniq -c
# 3. Find Slow URLs : awk '{total[$3] += $5; count[$3]++} END {for (url in total) print total[url]/count[url], url}' access.log | sort -nr | head
# 4. Status Code Count : awk '{print $4}' access.log | sort | uniq -c
# 5. Unique users Count : awk '{print $2}' access.log | sort -u | wc -l