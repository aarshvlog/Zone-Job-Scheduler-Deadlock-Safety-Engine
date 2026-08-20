import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
"""Round Robin simulator for quantum 3 and 6."""
from jobs import JOBS
from collections import deque

TIE_RULE = "earlier arrival_time, then lower job_id"

def round_robin(quantum):
    jobs = sorted(JOBS, key=lambda x: (x["arrival_time"], x["job_id"]))
    remaining = {j["job_id"]: j["burst_time"] for j in jobs}
    completion = {}
    ready = deque()
    time = 0
    next_index = 0
    dispatches = []
    last_job = None
    context_switches = 0

    while len(completion) < len(jobs):
        while next_index < len(jobs) and jobs[next_index]["arrival_time"] <= time:
            ready.append(jobs[next_index])
            next_index += 1

        if not ready:
            time = jobs[next_index]["arrival_time"]
            continue

        job = ready.popleft()
        jid = job["job_id"]
        if last_job is not None and last_job != jid:
            context_switches += 1
        last_job = jid

        run_for = min(quantum, remaining[jid])
        start = time
        time += run_for
        remaining[jid] -= run_for
        dispatches.append((jid, start, time))

        # Boundary convention: arrivals at the exact expiration tick
        # enter before the expired job is appended back.
        while next_index < len(jobs) and jobs[next_index]["arrival_time"] <= time:
            ready.append(jobs[next_index])
            next_index += 1

        if remaining[jid] > 0:
            ready.append(job)
        else:
            completion[jid] = time

    rows = []
    for j in JOBS:
        ta = completion[j["job_id"]] - j["arrival_time"]
        w = ta - j["burst_time"]
        rows.append((j["job_id"], w, ta, completion[j["job_id"]]))
    avg_w = sum(r[1] for r in rows) / len(rows)
    avg_t = sum(r[2] for r in rows) / len(rows)
    return rows, avg_w, avg_t, dispatches, context_switches

def print_result(q):
    rows, aw, at, dispatches, switches = round_robin(q)
    print(f"\nRound Robin, quantum={q}")
    print("------------------------")
    print(f"{'Job ID':<10}{'Waiting':>10}{'Turnaround':>12}{'Completion':>12}")
    for jid, w, ta, c in rows:
        print(f"{jid:<10}{w:>10}{ta:>12}{c:>12}")
    print(f"Average waiting time: {aw:.3f}")
    print(f"Average turnaround time: {at:.3f}")
    print(f"Dispatch slices: {len(dispatches)}")
    print(f"Context switches (job changes): {switches}")
    print("Dispatch sequence:", " -> ".join(d[0] for d in dispatches))

if __name__ == "__main__":
    print("Tie rule:", TIE_RULE)
    print_result(3)
    print_result(6)
