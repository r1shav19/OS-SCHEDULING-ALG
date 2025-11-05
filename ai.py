from __future__ import annotations
from typing import List, Dict
import statistics


def suggest_algorithm(rows: List[Dict]) -> str:
    if not rows:
        return "MLFQ"

    bursts = [int(r.get("Burst", 0)) for r in rows if r.get("Burst") is not None]
    arrivals = [int(r.get("Arrival", 0)) for r in rows if r.get("Arrival") is not None]
    priorities = [int(r.get("Priority", 0)) for r in rows if r.get("Priority") is not None]

    burst_var = statistics.pvariance(bursts) if len(bursts) >= 2 else 0
    arrival_span = (max(arrivals) - min(arrivals)) if arrivals else 0
    has_priorities = any(p != 0 for p in priorities)
    short_jobs_ratio = sum(1 for b in bursts if b <= max(1, int(statistics.mean(bursts)))) / len(bursts) if bursts else 0

    # Heuristic rules
    if has_priorities and short_jobs_ratio < 0.6:
        return "Priority"
    if burst_var > (statistics.mean(bursts) if bursts else 1) and short_jobs_ratio > 0.5:
        return "SJF"
    if arrival_span > (statistics.mean(bursts) * 2 if bursts else 2):
        return "Round Robin"
    return "MLFQ"
