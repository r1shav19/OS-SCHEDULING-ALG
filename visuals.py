from __future__ import annotations
from typing import List, Dict
import plotly.graph_objects as go
from algorithms import Segment, Result


def gantt_figure(segments: List[Segment]):
    if not segments:
        return go.Figure()
    pids = list({s.pid for s in segments})
    y_index = {pid: i for i, pid in enumerate(sorted(pids))}

    bars = []
    for s in segments:
        bars.append(
            go.Bar(
                x=[s.end - s.start],
                y=[y_index[s.pid]],
                base=[s.start],
                orientation="h",
                name=s.pid,
                hovertemplate=f"PID={s.pid}<br>start={s.start}<br>end={s.end}<extra></extra>",
                showlegend=False,
            )
        )

    fig = go.Figure(data=bars)
    fig.update_yaxes(
        tickmode="array",
        tickvals=list(y_index.values()),
        ticktext=list(y_index.keys()),
        title_text="Process"
    )
    max_end = max(s.end for s in segments)
    fig.update_xaxes(range=[0, max_end], title_text="Time")
    fig.update_layout(barmode="stack", title="Gantt Chart", height=300 + 20 * len(y_index))
    return fig


def metrics_table(result: Result):
    headers = ["PID", "Waiting", "Turnaround", "Completion"]
    rows: List[List] = []
    for pid in sorted(result.waiting_times.keys()):
        rows.append([
            pid,
            result.waiting_times[pid],
            result.turnaround_times[pid],
            result.completion_times.get(pid, 0),
        ])
    fig = go.Figure(data=[go.Table(header=dict(values=headers), cells=dict(values=list(zip(*rows)) if rows else [[], [], [], []]))])
    fig.update_layout(title=f"Averages: waiting={result.average_waiting:.2f}, turnaround={result.average_turnaround:.2f}")
    return fig


def comparison_bar_chart(name_to_result: Dict[str, Result]):
    algos = list(name_to_result.keys())
    avg_wait = [name_to_result[a].average_waiting for a in algos]
    avg_tat = [name_to_result[a].average_turnaround for a in algos]

    fig = go.Figure()
    fig.add_bar(x=algos, y=avg_wait, name="Avg Waiting")
    fig.add_bar(x=algos, y=avg_tat, name="Avg Turnaround")
    fig.update_layout(barmode="group", title="Algorithm Performance Comparison")
    return fig
