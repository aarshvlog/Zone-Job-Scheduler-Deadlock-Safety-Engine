"""
Fixed input for the Smart City multi-zone scheduling engine.

PCB mapping:
- job_id is the Process ID (PID).
- priority is the scheduling information (lower number means higher priority).

The remaining fields—arrival_time, burst_time, and zone—are simulation-only
metadata used by the scheduling algorithms and are not PCB fields.
"""

JOBS = [
    {"job_id": "21-101", "zone": "Zone-A", "arrival_time": 0, "burst_time": 8, "priority": 3},
    {"job_id": "21-102", "zone": "Zone-A", "arrival_time": 1, "burst_time": 4, "priority": 1},
    {"job_id": "22-101", "zone": "Zone-B", "arrival_time": 2, "burst_time": 9, "priority": 4},
    {"job_id": "22-302", "zone": "Zone-B", "arrival_time": 3, "burst_time": 5, "priority": 2},
    {"job_id": "23-301", "zone": "Zone-C", "arrival_time": 4, "burst_time": 2, "priority": 1},
    {"job_id": "23-102", "zone": "Zone-C", "arrival_time": 5, "burst_time": 6, "priority": 5},
    {"job_id": "21-103", "zone": "Zone-A", "arrival_time": 6, "burst_time": 3, "priority": 2},
    {"job_id": "22-303", "zone": "Zone-B", "arrival_time": 8, "burst_time": 7, "priority": 3},
]
