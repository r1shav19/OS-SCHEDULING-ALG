# CPU Scheduling Simulator (Streamlit)

An interactive Streamlit app to simulate CPU scheduling algorithms:
- FCFS (First Come First Serve)
- SJF (Shortest Job First)
- Priority Scheduling
- Round Robin
- Multilevel Queue (MLQ)
- Multilevel Feedback Queue (MLFQ)

Features:
- Editable process table (PID, Arrival, Burst, Priority)
- Gantt charts, average waiting/turnaround times
- Real-time queue visualization and execution animation
- Side-by-side comparison across algorithms
- AI-based algorithm suggestion

## Quick Start

1. Create and activate a virtual environment (recommended)
`ash
python -m venv .venv
. .venv/bin/activate  # Windows: .venv\Scripts\activate
`

2. Install dependencies
`ash
pip install -r requirements.txt
`

3. Run the app
`ash
streamlit run app.py
`

## Project Structure
`
app.py
algorithms.py
visuals.py
ai.py
pages/
  Compare.py
`

Notes:
- Priority Scheduling is non-preemptive. RR/MLQ/MLFQ are preemptive.
- Time unit is arbitrary. Quantum applies to RR/MLQ/MLFQ.
