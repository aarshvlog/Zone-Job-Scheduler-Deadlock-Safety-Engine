"""Banker's Algorithm for the specified Smart City resource scenario.

Specification correction:
The prompt prints P2 Allocation as [3,6,2], which is inconsistent with
P2 Max [9,0,2] because it creates negative Need. The acceptance criteria
require the standard valid state and safe requests, so this implementation
uses P2 Allocation [3,0,2] and records that correction in README.md.
"""
from copy import deepcopy

PROCESSES = ["P0", "P1", "P2", "P3"]
AVAILABLE = [3, 3, 2]
MAX = {
    "P0": [7, 5, 3],
    "P1": [3, 2, 2],
    "P2": [9, 0, 2],
    "P3": [2, 2, 2],
}
ALLOCATION = {
    "P0": [0, 1, 0],
    "P1": [2, 0, 0],
    "P2": [3, 0, 2],
    "P3": [2, 1, 1],
}

def need_matrix(maximum=MAX, allocation=ALLOCATION):
    return {
        p: [maximum[p][i] - allocation[p][i] for i in range(3)]
        for p in PROCESSES
    }

def is_safe(available, allocation):
    need = need_matrix(MAX, allocation)
    work = available[:]
    finish = {p: False for p in PROCESSES}
    sequence = []

    changed = True
    while changed:
        changed = False
        for p in PROCESSES:
            if finish[p]:
                continue
            if all(need[p][i] <= work[i] for i in range(3)):
                for i in range(3):
                    work[i] += allocation[p][i]
                finish[p] = True
                sequence.append(p)
                changed = True

    return all(finish.values()), sequence

def request_check(process, request):
    need = need_matrix()
    if any(request[i] > need[process][i] for i in range(3)):
        return False, "Denied: request exceeds the process's remaining Need."
    if any(request[i] > AVAILABLE[i] for i in range(3)):
        return False, "Denied: request exceeds Available resources."

    new_available = [AVAILABLE[i] - request[i] for i in range(3)]
    new_allocation = deepcopy(ALLOCATION)
    new_allocation[process] = [
        new_allocation[process][i] + request[i] for i in range(3)
    ]
    safe, seq = is_safe(new_available, new_allocation)
    if safe:
        return True, f"Granted; resulting state is safe. Safe sequence: {' -> '.join(seq)}"
    return False, "Denied: granting the request would leave the system in an unsafe state."

if __name__ == "__main__":
    need = need_matrix()
    print("Available:", AVAILABLE)
    print("Max:", MAX)
    print("Allocation:", ALLOCATION)
    print("Need matrix:")
    for p in PROCESSES:
        print(f"  {p}: {need[p]}")

    safe, seq = is_safe(AVAILABLE, ALLOCATION)
    print(f"Initial state safe: {safe}")
    print("One valid safe sequence:", " -> ".join(seq))

    print("\nRequest (a): P1 requests [1, 0, 2]")
    granted, msg = request_check("P1", [1, 0, 2])
    print(msg)

    print("\nRequest (b): P0 requests [2, 0, 2]")
    granted, msg = request_check("P0", [2, 0, 2])
    print(msg)
