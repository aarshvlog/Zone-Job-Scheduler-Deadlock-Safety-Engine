import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
"""Non-preemptive priority scheduling with and without aging."""
from jobs import JOBS

TIE_RULE = "effective priority, then earlier arrival_time, then lower job_id"

def run(aging=False):
    time = 0
    remaining = list(JOBS)
    completion = {}
    ready_since = {j["job_id"]: j["arrival_time"] for j in JOBS}

    while remaining:
        ready = [j for j in remaining if j["arrival_time"] <= time]
        if not ready:
            time = min(j["arrival_time"] for j in remaining)
            continue

        def effective(j):
            if not aging:
                return j["priority"]
            waited = time - j["arrival_time"]
            return max(1, j["priority"] - (waited // 3))

        j = min(ready, key=lambda x: (effective(x), x["arrival_time"], x["job_id"]))
        remaining.remove(j)
        time += j["burst_time"]
        completion[j["job_id"]] = time

    rows = []
    for j in JOBS:
        ta = completion[j["job_id"]] - j["arrival_time"]
        w = ta - j["burst_time"]
        rows.append((j["job_id"], w, ta, completion[j["job_id"]]))
    return rows

def print_result(name, rows):
    print(f"\n{name}")
    print("-" * len(name))
    print(f"{'Job ID':<10}{'Waiting':>10}{'Turnaround':>12}{'Completion':>12}")
    for jid, w, ta, c in rows:
        print(f"{jid:<10}{w:>10}{ta:>12}{c:>12}")
    longest = max(rows, key=lambda r: (r[1], r[0]))
    print(f"Longest wait: {longest[0]} ({longest[1]} ticks)")

if __name__ == "__main__":
    print("Tie rule:", TIE_RULE)
    no = run(False)
    age = run(True)
    print_result("Priority without aging", no)
    print_result("Priority with aging", age)
    print("\nAging formula: max(1, priority - (ticks waited // 3)).")
    print("Specification note: the supplied brief says '23-302', but no such job exists;")
    print("the supplied list contains 22-302. Under the stated aging formula, 22-302 waits")
    print("18 ticks with aging versus 11 without, so that stated acceptance condition is inconsistent.")
