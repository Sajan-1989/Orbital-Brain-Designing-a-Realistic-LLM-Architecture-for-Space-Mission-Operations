from datetime import datetime, timedelta


# -----------------------------
# Utilities
# -----------------------------

def parse_time(ts):
    return datetime.fromisoformat(ts.replace("Z", ""))


# -----------------------------
# State History (plain list)
# -----------------------------

def add_state(state_history, new_state, window_minutes):
    """
    Adds a state and removes states older than window
    """
    state_history.append(new_state)

    latest_time = parse_time(new_state["state_time"])
    window = timedelta(minutes=window_minutes)

    filtered = []
    for s in state_history:
        t = parse_time(s["state_time"])
        if latest_time - t <= window:
            filtered.append(s)

    return filtered


# -----------------------------
# Derived Metrics
# -----------------------------

def compute_battery_trend(states):
    voltages = []

    for s in states:
        health = s.get("health")
        if isinstance(health, dict):
            v = health.get("battery_voltage")
            if v is not None:
                voltages.append(v)

    if len(voltages) < 2:
        return "INSUFFICIENT_DATA"

    return voltages[-1] - voltages[0]


def detect_mode_instability(states):
    modes = []

    for s in states:
        mode = s.get("mode")
        if mode:
            modes.append(mode)

    return len(set(modes)) > 1


# -----------------------------
# Window Builder
# -----------------------------

def build_state_window(states):
    if not states:
        return None

    window = {
        "window_start": states[0]["state_time"],
        "window_end": states[-1]["state_time"],
        "states": states,
        "derived_metrics": {
            "battery_voltage_trend": compute_battery_trend(states)
        },
        "flags": {
            "power_drop": False,
            "mode_instability": detect_mode_instability(states)
        }
    }

    trend = window["derived_metrics"]["battery_voltage_trend"]
    if isinstance(trend, float) and trend < -1.0:
        window["flags"]["power_drop"] = True

    return window