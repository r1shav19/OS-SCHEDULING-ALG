from __future__ import annotations
from dataclasses import dataclass
from typing import List, Dict, Tuple, Optional


@dataclass
class Process:
    pid: str
    arrival: int
    burst: int
    priority: int = 0


@dataclass
class Segment:
    pid: str
    start: int
    end: int


@dataclass
class Result:
    segments: List[Segment]
    waiting_times: Dict[str, int]
    turnaround_times: Dict[str, int]
    completion_times: Dict[str, int]
    average_waiting: float
    average_turnaround: float
    timeline_queue_states: List[Tuple[int, List[str]]]  # (time, queue_pids)


def _compute_metrics(segments: List[Segment], processes: List[Process]) -> Result:
    completion: Dict[str, int] = {}
    for seg in segments:
        completion[seg.pid] = seg.end

    waiting: Dict[str, int] = {}
    turnaround: Dict[str, int] = {}
    for p in processes:
        ct = completion.get(p.pid, 0)
        tat = ct - p.arrival
        wt = tat - p.burst
        waiting[p.pid] = max(0, wt)
        turnaround[p.pid] = max(0, tat)

    avg_w = sum(waiting.values()) / len(processes) if processes else 0.0
    avg_t = sum(turnaround.values()) / len(processes) if processes else 0.0

    return Result(
        segments=segments,
        waiting_times=waiting,
        turnaround_times=turnaround,
        completion_times=completion,
        average_waiting=avg_w,
        average_turnaround=avg_t,
        timeline_queue_states=[],
    )


def fcfs(processes: List[Process]) -> Result:
    time = 0
    segments: List[Segment] = []
    for p in sorted(processes, key=lambda x: (x.arrival, x.pid)):
        if time < p.arrival:
            time = p.arrival
        start = time
        end = time + p.burst
        segments.append(Segment(p.pid, start, end))
        time = end
    res = _compute_metrics(segments, processes)
    return res


def sjf_non_preemptive(processes: List[Process]) -> Result:
    time = 0
    completed = set()
    segments: List[Segment] = []
    n = len(processes)
    while len(completed) < n:
        available = [p for p in processes if p.arrival <= time and p.pid not in completed]
        if not available:
            time = min(p.arrival for p in processes if p.pid not in completed)
            continue
        p = min(available, key=lambda x: (x.burst, x.arrival, x.pid))
        start = time
        end = time + p.burst
        segments.append(Segment(p.pid, start, end))
        time = end
        completed.add(p.pid)
    return _compute_metrics(segments, processes)


def priority_non_preemptive(processes: List[Process]) -> Result:
    time = 0
    completed = set()
    segments: List[Segment] = []
    n = len(processes)
    while len(completed) < n:
        available = [p for p in processes if p.arrival <= time and p.pid not in completed]
        if not available:
            time = min(p.arrival for p in processes if p.pid not in completed)
            continue
        p = min(available, key=lambda x: (x.priority, x.arrival, x.pid))
        start = time
        end = time + p.burst
        segments.append(Segment(p.pid, start, end))
        time = end
        completed.add(p.pid)
    return _compute_metrics(segments, processes)


def round_robin(processes: List[Process], quantum: int = 2) -> Result:
    time = 0
    ready: List[Process] = []
    remaining: Dict[str, int] = {p.pid: p.burst for p in processes}
    segments: List[Segment] = []
    queue_states: List[Tuple[int, List[str]]] = []

    arrivals = sorted(processes, key=lambda p: (p.arrival, p.pid))
    i = 0
    n = len(arrivals)

    def push_arrivals_up_to(t: int):
        nonlocal i
        while i < n and arrivals[i].arrival <= t:
            ready.append(arrivals[i])
            i += 1

    push_arrivals_up_to(0)
    while ready or i < n or any(remaining.values()):
        if not ready:
            next_t = arrivals[i].arrival if i < n else time
            time = max(time, next_t)
            push_arrivals_up_to(time)
            if not ready and not any(remaining.values()):
                break
        if not ready:
            continue
        current = ready.pop(0)
        exec_time = min(quantum, remaining[current.pid])
        start = time
        end = time + exec_time
        segments.append(Segment(current.pid, start, end))
        time = end
        push_arrivals_up_to(time)
        remaining[current.pid] -= exec_time
        queue_states.append((time, [p.pid for p in ready]))
        if remaining[current.pid] > 0:
            ready.append(current)
    res = _compute_metrics(segments, processes)
    res.timeline_queue_states = queue_states
    return res


def multilevel_queue(processes: List[Process], quantum_fg: int = 2) -> Result:
    # Two queues: foreground (RR), background (FCFS). Foreground has strict priority
    time = 0
    fg: List[Process] = []
    bg: List[Process] = []
    remaining: Dict[str, int] = {p.pid: p.burst for p in processes}
    segments: List[Segment] = []
    queue_states: List[Tuple[int, List[str]]] = []

    arrivals = sorted(processes, key=lambda p: (p.arrival, p.pid))
    i = 0

    def push_arrivals_up_to(t: int):
        nonlocal i
        while i < len(arrivals) and arrivals[i].arrival <= t:
            # Heuristic: priority <= 1 -> foreground, else background
            (fg if arrivals[i].priority <= 1 else bg).append(arrivals[i])
            i += 1

    push_arrivals_up_to(0)
    while fg or bg or i < len(arrivals):
        if not fg and not bg:
            time = max(time, arrivals[i].arrival)
            push_arrivals_up_to(time)
            continue

        if fg:
            current = fg.pop(0)
            exec_time = min(quantum_fg, remaining[current.pid])
            start = time
            end = time + exec_time
            segments.append(Segment(current.pid, start, end))
            time = end
            push_arrivals_up_to(time)
            remaining[current.pid] -= exec_time
            queue_states.append((time, [p.pid for p in fg] + [f"bg:{p.pid}" for p in bg]))
            if remaining[current.pid] > 0:
                fg.append(current)
        else:
            current = bg.pop(0)
            exec_time = remaining[current.pid]
            start = time
            end = time + exec_time
            segments.append(Segment(current.pid, start, end))
            time = end
            push_arrivals_up_to(time)
            remaining[current.pid] = 0
            queue_states.append((time, [p.pid for p in fg] + [f"bg:{p.pid}" for p in bg]))
    res = _compute_metrics(segments, processes)
    res.timeline_queue_states = queue_states
    return res


def mlfq(processes: List[Process], quanta: Tuple[int, int, int] = (2, 4, 8), boost_interval: Optional[int] = 0) -> Result:
    # Three queues with decreasing priority and increasing quantum; optional periodic priority boost
    time = 0
    q0: List[Process] = []
    q1: List[Process] = []
    q2: List[Process] = []
    remaining: Dict[str, int] = {p.pid: p.burst for p in processes}
    segments: List[Segment] = []
    queue_states: List[Tuple[int, List[str]]] = []

    arrivals = sorted(processes, key=lambda p: (p.arrival, p.pid))
    i = 0
    last_boost = 0

    def push_arrivals_up_to(t: int):
        nonlocal i
        while i < len(arrivals) and arrivals[i].arrival <= t:
            q0.append(arrivals[i])
            i += 1

    def boost():
        nonlocal q0, q1, q2
        q0.extend(q1)
        q0.extend(q2)
        q1 = []
        q2 = []

    push_arrivals_up_to(0)
    while q0 or q1 or q2 or i < len(arrivals):
        if boost_interval and time - last_boost >= boost_interval:
            boost()
            last_boost = time

        if not (q0 or q1 or q2):
            time = max(time, arrivals[i].arrival)
            push_arrivals_up_to(time)
            continue

        current_q, quantum = (q0, quanta[0]) if q0 else ((q1, quanta[1]) if q1 else (q2, quanta[2]))
        current = current_q.pop(0)
        exec_time = min(quantum, remaining[current.pid])
        start = time
        end = time + exec_time
        segments.append(Segment(current.pid, start, end))
        time = end
        push_arrivals_up_to(time)
        remaining[current.pid] -= exec_time
        queue_states.append((time, [f"q0:{p.pid}" for p in q0] + [f"q1:{p.pid}" for p in q1] + [f"q2:{p.pid}" for p in q2]))
        if remaining[current.pid] > 0:
            if current_q is q0:
                q1.append(current)
            elif current_q is q1:
                q2.append(current)
            else:
                q2.append(current)
    res = _compute_metrics(segments, processes)
    res.timeline_queue_states = queue_states
    return res


ALGO_MAP = {
    "FCFS": fcfs,
    "SJF": sjf_non_preemptive,
    "Priority": priority_non_preemptive,
    "Round Robin": round_robin,
    "MLQ": multilevel_queue,
    "MLFQ": mlfq,
}


def build_processes(rows: List[Dict]) -> List[Process]:
    processes: List[Process] = []
    for r in rows:
        if not r.get("PID"):
            continue
        pid = str(r["PID"]).strip()
        arrival = int(r.get("Arrival", 0))
        burst = int(r.get("Burst", 0))
        priority = int(r.get("Priority", 0))
        processes.append(Process(pid=pid, arrival=arrival, burst=burst, priority=priority))
    return processes
