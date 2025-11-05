from __future__ import annotations
import pandas as pd
import streamlit as st

from algorithms import build_processes, ALGO_MAP, round_robin, multilevel_queue, mlfq
from visuals import gantt_figure, comparison_bar_chart, metrics_table

st.set_page_config(page_title="Compare Algorithms", layout="wide")

st.title("Compare Algorithms")

st.markdown("Provide processes below or return to main page to edit the shared table.")

if "process_df" in st.session_state:
    df = st.session_state["process_df"].copy()
else:
    df = pd.DataFrame([
        {"PID": "P1", "Arrival": 0, "Burst": 5, "Priority": 1},
        {"PID": "P2", "Arrival": 1, "Burst": 3, "Priority": 2},
        {"PID": "P3", "Arrival": 2, "Burst": 8, "Priority": 0},
    ])


df = st.data_editor(df, num_rows="dynamic", key="compare_editor", use_container_width=True)

cols = st.columns(3)
with cols[0]:
    quantum = st.number_input("RR/MLFQ Base Quantum", min_value=1, value=2, step=1)
with cols[1]:
    mlq_foreground_q = st.number_input("MLQ Foreground Quantum", min_value=1, value=2, step=1)
with cols[2]:
    mlfq_boost = st.number_input("MLFQ Boost Interval (0=off)", min_value=0, value=0, step=1)

run = st.button("Run Comparison")

if run:
    procs = build_processes(df.to_dict(orient="records"))
    if not procs:
        st.warning("Please add at least one process.")
    else:
        results = {}
        for name, fn in ALGO_MAP.items():
            if name == "Round Robin":
                results[name] = fn(procs, quantum=int(quantum))
            elif name == "MLQ":
                results[name] = multilevel_queue(procs, quantum_fg=int(mlq_foreground_q))
            elif name == "MLFQ":
                results[name] = mlfq(procs, quanta=(int(quantum), int(quantum) * 2, int(quantum) * 4), boost_interval=int(mlfq_boost))
            else:
                results[name] = fn(procs)

        st.plotly_chart(comparison_bar_chart(results), use_container_width=True)

        st.subheader("Gantt Charts")
        grid = st.columns(3)
        names = list(results.keys())
        for i, name in enumerate(names):
            with grid[i % 3]:
                st.markdown(f"**{name}**")
                st.plotly_chart(gantt_figure(results[name].segments), use_container_width=True)

        st.subheader("Metrics Tables")
        grid2 = st.columns(3)
        for i, name in enumerate(names):
            with grid2[i % 3]:
                st.markdown(f"**{name}**")
                st.plotly_chart(metrics_table(results[name]), use_container_width=True)
