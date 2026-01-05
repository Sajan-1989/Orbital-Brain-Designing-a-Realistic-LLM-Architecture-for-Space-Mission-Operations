from datetime import datetime
from State_Builder_modules.state_builder_utils import build_mission_state

state_time = datetime.now()
state = build_mission_state(
    mission_id="MISSION_ALPHA",
    spacecraft_id="SC_ALPHA",
    state_time=state_time
)

print("\n--- MISSION STATE ---")
for k, v in state.items():
    print(f"{k}: {v}")
