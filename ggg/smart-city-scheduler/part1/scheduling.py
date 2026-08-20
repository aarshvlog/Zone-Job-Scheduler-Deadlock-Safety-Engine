import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
"""FCFS, non-preemptive SJF, and SRTF for the fixed Smart City job list."""
from jobs import JOBS

TIE_RULE = "earlier arrival_time, then lower job_id"

def finish_metrics(order, completion):
    rows = []
    by_id = {j["job_id"]: j for j in JOBS}
    for j in JOBS:
        jid = j["job_id"]
        turnaround = completion[jid] - j["arrival_time"]
        waiting = turnaround - j["burst_time"]
        rows.append((jid, waiting, turnaround, completion[jid]))
    return rows

def fcfs():
    time = 0
    completion = {}
    for j in sorted(JOBS, key=lambda x: (x["arrival_time"], x["job_id"])):
        time = max(time, j["arrival_time"])
        time += j["burst_time"]
        completion[j["job_id"]] = time
    return finish_metrics(JOBS, completion)

def sjf():
    time = 0
    remaining = list(JOBS)
    completion = {}
    while remaining:
        ready = [j for j in remaining if j["arrival_time"] <= time]
        if not ready:
            time = min(j["arrival_time"] for j in remaining)
            ready = [j for j in remaining if j["arrival_time"] <= time]
        j = min(ready, key=lambda x: (x["burst_time"], x["arrival_time"], x["job_id"]))
        remaining.remove(j)
        time += j["burst_time"]
        completion[j["job_id"]] = time
    return finish_metrics(JOBS, completion)

def srtf():
    time = 0
    remaining = {j["job_id"]: j["burst_time"] for j in JOBS}
    completion = {}
    while len(completion) < len(JOBS):
        ready = [
            j for j in JOBS
            if j["arrival_time"] <= time and remaining[j["job_id"]] > 0
        ]
        if not ready:
            time = min(j["arrival_time"] for j in JOBS if remaining[j["job_id"]] > 0)
            continue
        j = min(
            ready,
            key=lambda x: (remaining[x["job_id"]], x["arrival_time"], x["job_id"])
        )
        jid = j["job_id"]
        remaining[jid] -= 1
        time += 1
        if remaining[jid] == 0:
            completion[jid] = time
    return finish_metrics(JOBS, completion)

def print_result(name, rows):
    print(f"\n{name}")
    print("-" * len(name))
    print(f"{'Job ID':<10}{'Waiting':>10}{'Turnaround':>12}{'Completion':>12}")
    for jid, w, ta, c in rows:
        print(f"{jid:<10}{w:>10}{ta:>12}{c:>12}")
    avg_w = sum(r[1] for r in rows) / len(rows)
    avg_t = sum(r[2] for r in rows) / len(rows)
    print(f"Average waiting time: {avg_w:.3f}")
    print(f"Average turnaround time: {avg_t:.3f}")

if __name__ == "__main__":
    print("Tie rule:", TIE_RULE)
    results = {"FCFS": fcfs(), "Non-preemptive SJF": sjf(), "SRTF": srtf()}
    for name, rows in results.items():
        print_result(name, rows)
