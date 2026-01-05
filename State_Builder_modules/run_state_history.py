from datetime import datetime, timedelta
from State_Builder_modules.state_builder_utils import build_mission_state
from State_Builder_modules.state_history_utils import add_state, build_state_window

state_history = []
WINDOW_MINUTES = 60

now = datetime.utcnow()

# Simulate sequential states
for i in range(5):
    t = now - timedelta(minutes=15 - i * 3)

    state = build_mission_state(
        mission_id="MISSION_ALPHA",
        spacecraft_id="SC_ALPHA",
        state_time=t
    )

    state_history = add_state(state_history, state, WINDOW_MINUTES)

window = build_state_window(state_history)

print(window)
print("\n--- STATE WINDOW ---")
print("Window:", window["window_start"], "→", window["window_end"])
print("Battery Trend:", window["derived_metrics"]["battery_voltage_trend"])
print("Flags:", window["flags"])
