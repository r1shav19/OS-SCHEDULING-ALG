from __future__ import annotations
import time
import pandas as pd
import streamlit as st

from algorithms import build_processes, ALGO_MAP, round_robin, multilevel_queue, mlfq
from visuals import gantt_figure, metrics_table
from ai import suggest_algorithm

st.set_page_config(page_title="CPU Scheduling Simulator", layout="wide")


def default_df() -> pd.DataFrame:
    return pd.DataFrame([
        {"PID": "P1", "Arrival": 0, "Burst": 5, "Priority": 1},
        {"PID": "P2", "Arrival": 1, "Burst": 3, "Priority": 2},
        {"PID": "P3", "Arrival": 2, "Burst": 8, "Priority": 0},
    ])


st.title("CPU Scheduling Simulator")

with st.sidebar:
    st.header("Inputs")
    st.markdown("Use the table to edit processes. Add/remove rows as needed.")

process_df: pd.DataFrame = st.session_state.get("process_df", default_df())
process_df = st.data_editor(
    process_df,
    num_rows="dynamic",
    key="process_editor",
    use_container_width=True,
)
st.session_state["process_df"] = process_df

cols = st.columns(4)
with cols[0]:
    algo = st.selectbox(
        "Algorithm",
        options=["FCFS", "SJF", "Priority", "Round Robin", "MLQ", "MLFQ"],
        index=0,
    )
with cols[1]:
    quantum = st.number_input("Quantum (RR/MLQ/MLFQ)", min_value=1, value=2, step=1)
with cols[2]:
    mlq_foreground_q = st.number_input("MLQ Foreground Quantum", min_value=1, value=2, step=1)
with cols[3]:
    mlfq_boost = st.number_input("MLFQ Boost Interval (0=off)", min_value=0, value=0, step=1)

suggest = st.button("AI Suggest Algorithm")
if suggest:
    suggestion = suggest_algorithm(process_df.to_dict(orient="records"))
    st.info(f"Suggested: {suggestion}")

run = st.button("Run Simulation")

if run:
    rows = process_df.to_dict(orient="records")
    procs = build_processes(rows)
    if not procs:
        st.warning("Please add at least one process.")
    else:
        if algo == "Round Robin":
            result = round_robin(procs, quantum=int(quantum))
        elif algo == "MLQ":
            result = multilevel_queue(procs, quantum_fg=int(mlq_foreground_q))
        elif algo == "MLFQ":
            result = mlfq(procs, quanta=(int(quantum), int(quantum) * 2, int(quantum) * 4), boost_interval=int(mlfq_boost))
        else:
            result = ALGO_MAP[algo](procs)

        left, right = st.columns([2, 1])
        with left:
            st.plotly_chart(gantt_figure(result.segments), use_container_width=True)
        with right:
            st.plotly_chart(metrics_table(result), use_container_width=True)

        st.subheader("Execution Animation")
        placeholder_chart = st.empty()
        placeholder_queue = st.empty()
        if not result.segments:
            st.write("No execution segments produced.")
        else:
            min_t = min(seg.start for seg in result.segments)
            max_t = max(seg.end for seg in result.segments)
            for t in range(min_t, max_t + 1):
                # Show a vertical cursor over time by redrawing figure with annotation
                fig = gantt_figure(result.segments)
                fig.add_vline(x=t, line_width=2, line_dash="dash", line_color="red")
                placeholder_chart.plotly_chart(fig, use_container_width=True)
                if result.timeline_queue_states:
                    # Find nearest queue state at or before time t
                    earlier = [qs for qs in result.timeline_queue_states if qs[0] <= t]
                    q = earlier[-1][1] if earlier else []
                    placeholder_queue.info(f"Time {t}: Ready Queue -> {q}")
                else:
                    placeholder_queue.info(f"Time {t}: Ready Queue -> N/A")
                time.sleep(0.1)

st.divider()

st.caption("Navigate to the Compare Algorithms page from the sidebar for side-by-side metrics.")
