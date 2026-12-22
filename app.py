import math
import streamlit as st

st.set_page_config(
    page_title="Intelligent Traffic Management",
    page_icon="🚦",
    layout="wide"
)

st.title("🚦 Intelligent Traffic Management System")
st.info("Prototype Mode: Simulated traffic observations")

# STEP 1: Junction configuration

st.header("1. Junction Configuration")

number_of_roads = st.selectbox(
    "Select number of incoming roads",
    [2, 3, 4, 5, 6],
    index=2
)

# STEP 2: Traffic data collection

st.header("2. Traffic Input")

roads = {}

for i in range(number_of_roads):

    road_name = f"Road {chr(65 + i)}"

    with st.expander(road_name, expanded=True):

        col1, col2, col3 = st.columns(3)

        vehicles = col1.number_input(
            "Waiting vehicles",
            min_value=0,
            value=10,
            key=f"vehicles_{i}"
        )

        waiting = col2.number_input(
            "Waiting time (seconds)",
            min_value=0,
            value=20,
            key=f"waiting_{i}"
        )

        congestion = col3.slider(
            "Congestion level",
            0, 100,
            value=50,
            key=f"congestion_{i}"
        )

        roads[road_name] = {
            "vehicles": vehicles,
            "waiting": waiting,
            "congestion": congestion
        }

# STEP 3: Priority calculation

st.divider()
st.header("3. Traffic Priority Analysis")

max_vehicles = max(
    1, max(r["vehicles"] for r in roads.values())
)

max_waiting = max(
    1, max(r["waiting"] for r in roads.values())
)

scores = {}

for road, data in roads.items():

    queue_score = data["vehicles"] / max_vehicles
    waiting_score = data["waiting"] / max_waiting
    congestion_score = data["congestion"] / 100

    score = (
        0.4 * queue_score
        + 0.4 * waiting_score
        + 0.2 * congestion_score
    )

    scores[road] = score

# STEP 4: Display results

st.divider()
st.header("4. Signal Priority Decision")

for road, score in scores.items():
    st.write(f"**{road}: {score:.3f}**")
    st.progress(score)

priority_road = max(scores, key=scores.get)

st.success(
    f"🚦 Highest priority: {priority_road}"
)

# STEP 5: Signal Scheduling Engine

st.divider()
st.header("5. Signal Scheduling Engine")

MIN_GREEN = 10
MAX_GREEN = 60
YELLOW_TIME = 3
ALL_RED_TIME = 2

# Sort roads by priority
sorted_roads = sorted(
    scores,
    key=scores.get,
    reverse=True
)

st.subheader("Proposed Signal Sequence")

for index, road in enumerate(sorted_roads):

    priority = scores[road]

    green_time = MIN_GREEN + int(
        priority * (MAX_GREEN - MIN_GREEN)
    )

    green_time = min(
        MAX_GREEN,
        max(MIN_GREEN, green_time)
    )

    st.write(f"### {index + 1}. {road}")

    col1, col2, col3 = st.columns(3)

    col1.metric("Green", f"{green_time} sec")
    col2.metric("Yellow", f"{YELLOW_TIME} sec")
    col3.metric("All-red", f"{ALL_RED_TIME} sec")

    st.progress(priority)

st.info(
    "This is a proposed scheduling sequence, "
    "not a live traffic signal controller."
)


# STEP 6: Automatic Signal Simulation

import time

st.divider()
st.header("6. Automatic Signal Simulation")

# Initialize simulation state
if "road_index" not in st.session_state:
    st.session_state.road_index = 0

if "signal_stage" not in st.session_state:
    st.session_state.signal_stage = 0

if "stage_start" not in st.session_state:
    st.session_state.stage_start = time.time()

# Keep road index valid if junction size changes
st.session_state.road_index %= len(sorted_roads)

stages = ["GREEN", "YELLOW", "ALL-RED"]

current_road = sorted_roads[st.session_state.road_index]
current_stage = stages[st.session_state.signal_stage]

# Calculate timing
priority = scores[current_road]

green_time = min(
    MAX_GREEN,
    max(
        MIN_GREEN,
        MIN_GREEN + int(priority * (MAX_GREEN - MIN_GREEN))
    )
)

durations = [green_time, YELLOW_TIME, ALL_RED_TIME]

elapsed = time.time() - st.session_state.stage_start

remaining = max(
    0,
    math.ceil(durations[st.session_state.signal_stage] - elapsed)
)

# Display signal
st.subheader(f"Current Road: {current_road}")

if current_stage == "GREEN":
    st.success("🟢 GREEN — Vehicles may proceed")
elif current_stage == "YELLOW":
    st.warning("🟡 YELLOW — Prepare to stop")
else:
    st.error("🔴 ALL-RED — All roads must stop")

st.metric("Time Remaining", f"{remaining} seconds")

# Manual advance button
if st.button("Advance Signal", key="advance_signal_button"):

    if st.session_state.signal_stage < 2:
        st.session_state.signal_stage += 1
    else:
        st.session_state.signal_stage = 0
        st.session_state.road_index = (
            st.session_state.road_index + 1
        ) % len(sorted_roads)

    st.session_state.stage_start = time.time()
    st.rerun()

# Automatic transition
if elapsed >= durations[st.session_state.signal_stage]:

    if st.session_state.signal_stage < 2:
        st.session_state.signal_stage += 1
    else:
        st.session_state.signal_stage = 0
        st.session_state.road_index = (
            st.session_state.road_index + 1
        ) % len(sorted_roads)

    st.session_state.stage_start = time.time()
    st.rerun()

# Refresh countdown
if remaining > 0:
    time.sleep(1)
    st.rerun()

# Reset button
if st.button("Reset Simulation", key="reset_simulation_button"):
    st.session_state.road_index = 0
    st.session_state.signal_stage = 0
    st.session_state.stage_start = time.time()
    st.rerun()
