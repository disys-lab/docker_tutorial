"""Question 1, reactor dataset.

    docker compose up -d
    open http://localhost:8512
"""
import sys
import altair as alt
import pandas as pd
import streamlit as st

sys.path.insert(0, "data")
from load_reactor import load_reactor          # noqa: E402

st.set_page_config(page_title="Reactor runs", layout="wide")


@st.cache_data
def get_readings():
    return load_reactor("data/reactor_sample_5k.csv")

#   {"Timestamp_min": 0, "Reactor_Temp_C": 85.0,
#    "Pressure_atm": 3.2, "Reactor_Run_ID": "1"}
readings = load_reactor("data/reactor_sample_5k.csv")

runs = []
for reading in readings:
    if reading["Reactor_Run_ID"] not in runs:
        runs.append(reading["Reactor_Run_ID"])
runs.sort(key=int)


st.header("Which Reactor runs go above the safe tempature")
st.write("Dataset: **reactor_sample_5k.csv**, 4,901 temperature and pressure "
    "readings from 27 batch reactor runs. Most runs sit near 85 °C. Pick "
    "runs and an alarm limit in the sidebar to see which runs cross it and "
    "how long they stay there.")
run_start = {}
for reading in readings:
    run = reading["Reactor_Run_ID"]
    if run not in run_start:
        run_start[run] = reading["Timestamp_min"]

# 1. The sidebar. Two widgets of different types, and both must change what
#    the page shows.
st.sidebar.title("Filters")
# TODO: for example a selectbox of runs and a slider on temperature
# run = st.sidebar.selectbox("Run", runs)
chosen_run = st.sidebar.multiselect(
    "Reactor runs", runs, default=["1", "2", "5", "17"],
    help="Which runs to include on the page.")
limit = st.sidebar.slider(
    "Alarm limit (°C)", min_value=80.0, max_value=110.0, value=90.0, step=0.5,
    help="Readings above this temperature count as over the limit.")
show_pressure = st.sidebar.toggle(
    "Show pressure chart", value=True)

if not chosen_run:
    st.warning("No runs are selected. Choose at least one run in the sidebar.")
    st.stop()

# Keep the rows that match the sidebar.
shown = []
for reading in readings:
    if reading["Reactor_Run_ID"] in chosen_run:
        run = reading["Reactor_Run_ID"]
        shown.append({
            "Run": run,
            "Minute in run": reading["Timestamp_min"] - run_start[run],
            "Temperature (°C)": reading["Reactor_Temp_C"],
            "Pressure (atm)": reading["Pressure_atm"],
            "Over limit": reading["Reactor_Temp_C"] > limit,
        })
over = [row for row in shown if row["Over limit"]]
runs_over = sorted({row["Run"] for row in over}, key=int)
# 2. At least three metrics, and they must change when the sidebar changes.
a, b, c = st.columns(3)
a.metric("Readings shown", f"{len(shown):,}")
a.caption(f"from {len(chosen_run)} run(s)")
b.metric("Peak temperature", f"{max(r['Temperature (°C)'] for r in shown):.1f} °C")
c.metric("Minutes over limit", f"{len(over):,}",
         delta=f"{100 * len(over) / len(shown):.1f}% of readings",
         delta_color="inverse")


# 3. Lay the charts out in columns or tabs.
tab_one, tab_two = st.tabs(["Temperature over time", "Minutes over limit by run"])

# A chart takes a list of dictionaries. Build the rows first, then draw.
# chart_rows = []
# for reading in shown:
#     chart_rows.append({"Minute": reading["Timestamp_min"],
#                        "Temperature": reading["Reactor_Temp_C"]})
# tab_one.line_chart(chart_rows, x="Minute", y="Temperature")
frame = pd.DataFrame(shown)

with tab_one:
    left, right = st.columns([3, 2]) if show_pressure else (st.container(), None)

    lines = alt.Chart(frame).mark_line(strokeWidth=1.5).encode(
        x=alt.X("Minute in run:Q", title="Minutes since the run started"),
        y=alt.Y("Temperature (°C):Q", scale=alt.Scale(zero=False),
                title="Temperature (°C)"),
        color=alt.Color("Run:N", sort=chosen_run, title="Run"),
        tooltip=["Run", "Minute in run", "Temperature (°C)", "Pressure (atm)"],
    )
    rule = alt.Chart(pd.DataFrame({"limit": [limit]})).mark_rule(
        color="#b42318", strokeDash=[6, 4]).encode(y="limit:Q")
    left.subheader("Temperature in each run")
    left.altair_chart(lines + rule, width="stretch")
    left.caption(f"The dashed red line is the alarm limit, {limit:.1f} °C.")

    if show_pressure:
        right.subheader("Pressure in each run")
        right.line_chart(frame, x="Minute in run", y="Pressure (atm)",
                         color="Run", x_label="Minutes since the run started",
                         y_label="Pressure (atm)")

per_run = []
for run in chosen_run:
    rows = [row for row in shown if row["Run"] == run]
    per_run.append({
        "Run": run,
        "Minutes over limit": sum(1 for row in rows if row["Over limit"]),
        "Run length (min)": len(rows),
        "Peak temperature (°C)": max(row["Temperature (°C)"] for row in rows),
    })
per_run.sort(key=lambda row: row["Minutes over limit"], reverse=True)

with tab_two:
    st.subheader(f"How many minutes each run spent above {limit:.1f} °C")
    bars = alt.Chart(pd.DataFrame(per_run)).mark_bar(color="#2f6f9f").encode(
        x=alt.X("Minutes over limit:Q", title="Minutes over the limit"),
        y=alt.Y("Run:N", sort="-x", title="Run"),
        tooltip=["Run", "Minutes over limit", "Run length (min)",
                 "Peak temperature (°C)"],
    )
    st.altair_chart(bars, width="stretch")
# 4. The rows behind one chart, hidden until the user asks.
with st.expander("Show the table behind the 'minutes over limit' chart"):
    st.dataframe(per_run, width="stretch", hide_index=True)