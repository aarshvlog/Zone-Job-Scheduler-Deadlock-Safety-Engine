# Smart City Zone Job-Scheduler, Deadlock-Safety Engine & Secure Cloud-IoT Deployment Blueprint

This repository is the complete submission for the Smart City multi-zone compute-layer assignment. Part 1 is a runnable Python implementation using only the standard library. Part 2 is the written deployment blueprint for deploying this exact Part 1 engine.

## Repository structure

```text
smart-city-scheduler/
├── README.md
├── jobs.py
├── part1/
│   ├── scheduling.py
│   ├── round_robin.py
│   ├── priority.py
│   ├── peterson.py
│   ├── bankers.py
│   └── memory_translation.py
├── output/
│   ├── scheduling_output.txt
│   ├── round_robin_output.txt
│   ├── priority_output.txt
│   ├── peterson_output.txt
│   ├── bankers_output.txt
│   └── memory_output.txt
└── docs/
    └── architecture_blueprint.md
```

## Requirements

- Python 3.9 or newer.
- No external Python packages are required.

## Run every Part 1 script

Run these commands from the repository root:

```bash
python jobs.py
python part1/scheduling.py
python part1/round_robin.py
python part1/priority.py
python part1/peterson.py
python part1/bankers.py
python part1/memory_translation.py
```

The scripts print their results to the terminal. Reproducible outputs are also committed under `output/`.

## Fixed input

`jobs.py` is the single source of truth. The scheduling scripts import `JOBS` from it; they do not re-type the job list.

`job_id` is the Process ID (PID), and `priority` is the scheduling information. `arrival_time`, `burst_time`, and `zone` are simulation-only metadata.

## Expected measured results

### Scheduling

| Algorithm | Average waiting | Average turnaround |
|---|---:|---:|
| FCFS | 17.125 | 22.625 |
| Non-preemptive SJF | 13.000 | 18.500 |
| SRTF | 11.500 | 17.000 |

Tie rule: earlier arrival time, then lower job ID. SJF/SRTF use burst time / remaining time as the primary criterion.

### Round Robin

| Quantum | Dispatch slices | Context switches | Average waiting | Average turnaround |
|---:|---:|---:|---:|---:|
| 3 | 17 | 16 | 22.625 | 28.125 |
| 6 | 11 | 10 | 20.375 | 25.875 |

The simulation uses zero context-switch cost. When a quantum expires exactly when a new job arrives, the newly arrived job is enqueued before the expired job is re-added. In a real OS, quantum 3 would therefore be expected to cause more switching overhead than quantum 6 because this simulation observes 16 job changes versus 10.

### Priority

The no-aging run has `23-102` as its longest-waiting job. Aging changes the longest-waiting job to `22-303`.

**Specification inconsistency:** the supplied brief says `23-302`, but the fixed job list contains `22-302` and no `23-302`. The implementation follows the stated aging formula exactly: `max(1, priority - (ticks waited // 3))`. With that formula, `22-302` waits 11 ticks without aging and 18 with aging, so the sentence in the brief requiring its wait to become strictly lower is mathematically inconsistent. The implementation does not silently change the formula or the fixed jobs to force a contradictory acceptance condition.

### Peterson's Algorithm

The unsynchronized demonstration intentionally forces a read-modify-write interleaving and should produce at least one result other than 85. The Peterson-protected version produces 85 on all five runs.

### Banker's Algorithm

The prompt contains an inconsistent P2 allocation: it gives P2 Allocation as `[3, 6, 2]` while P2 Max is `[9, 0, 2]`, which would make Need negative. To satisfy the mathematically valid scenario and the explicit acceptance criteria, `part1/bankers.py` uses the standard valid P2 allocation `[3, 0, 2]`. This gives:

```text
Need:
P0 [7,4,3]
P1 [1,2,2]
P2 [6,0,0]
P3 [0,1,1]
```

The initial state is safe. Request `P1 [1,0,2]` is granted; request `P0 [2,0,2]` is denied because the resulting state is unsafe, not merely because of an availability failure.

### Memory translation

Paging:

- 260 -> 5380
- 1500 -> 2524
- 3000 -> 10168
- 5000 -> page fault

Segmentation:

- `(0,150)` -> 1150
- `(1,350)` -> segmentation fault
- `(2,100)` -> 600

## Task 8: production scheduling choice

**Production choice: Priority scheduling.**

The reason is that the fixed workload explicitly supplies a priority field where lower numbers represent more urgent jobs, which is appropriate for public-safety alerts and other zone-controller work.

The other families are less suitable for this workload for distinct, measured reasons:

1. **FCFS:** its measured average waiting time is **17.125 ticks**, higher than SJF's 13.000 and SRTF's 11.500.
2. **SJF/SRTF family:** although SRTF has the best measured average waiting time at **11.500 ticks**, SRTF requires remaining-burst estimates and is preemptive; that complexity is unnecessary when the workload already supplies explicit priority information.
3. **Round Robin:** quantum 3 produces **16 context switches**, compared with 10 for quantum 6; frequent job changes add avoidable real-OS scheduling overhead, while Round Robin does not directly encode the supplied urgency values.
4. **Priority scheduling:** chosen because its supplied priority field directly expresses workload urgency; the measured runs also show that aging changes the longest wait from `23-102` to `22-303`, providing an anti-starvation mechanism.

This choice refers to the exact scheduler engine implemented in Part 1, not a replacement implementation.

## Part 2 blueprint

See [`docs/architecture_blueprint.md`](docs/architecture_blueprint.md).

The blueprint explicitly describes deploying the Part 1 scheduler, synchronization, Banker's-Algorithm, and memory-translation engine as the Cloud Platform Layer.
