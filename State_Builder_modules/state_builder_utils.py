import os
import json
from datetime import datetime, timedelta

DATA_ROOT = "data"


# -----------------------------
# Time utilities
# -----------------------------

def parse_utc(ts):
    return datetime.fromisoformat(ts.replace("Z", ""))


def within_window(t, center, window_sec):
    return abs((t - center).total_seconds()) <= window_sec


# -----------------------------
# Loaders (raw facts)
# -----------------------------

def load_latest_telemetry(spacecraft_id, center_time, window_sec=120):
    telemetry_dir = os.path.join(DATA_ROOT, "telemetry", spacecraft_id)
    if not os.path.exists(telemetry_dir):
        return None

    closest = None
    closest_dt = None

    for file in os.listdir(telemetry_dir):
        with open(os.path.join(telemetry_dir, file)) as f:
            data = json.load(f)
            t = parse_utc(data["timestamp"])
            if within_window(t, center_time, window_sec):
                dt = abs((t - center_time).total_seconds())
                if closest_dt is None or dt < closest_dt:
                    closest = data
                    closest_dt = dt

    return closest


def load_latest_log(mission_id, center_time, window_sec=300):
    logs_dir = os.path.join(DATA_ROOT, "logs", mission_id)
    if not os.path.exists(logs_dir):
        return None

    latest = None

    for file in os.listdir(logs_dir):
        with open(os.path.join(logs_dir, file)) as f:
            text = f.read()
            latest = text  # logs are contextual, not numeric

    return latest


def load_latest_oem(mission_id):
    oem_dir = os.path.join(DATA_ROOT, "oem", mission_id)
    if not os.path.exists(oem_dir):
        return None

    files = sorted(os.listdir(oem_dir))
    if not files:
        return None

    with open(os.path.join(oem_dir, files[-1])) as f:
        return f.read()


def load_latest_aem(mission_id):
    aem_dir = os.path.join(DATA_ROOT, "aem", mission_id)
    if not os.path.exists(aem_dir):
        return None

    files = sorted(os.listdir(aem_dir))
    if not files:
        return None

    with open(os.path.join(aem_dir, files[-1])) as f:
        return f.read()

def build_mission_state(mission_id, spacecraft_id, state_time):
    """
    Builds a belief snapshot at state_time
    """

    telemetry = load_latest_telemetry(spacecraft_id, state_time)
    oem = load_latest_oem(mission_id)
    aem = load_latest_aem(mission_id)
    ops_log = load_latest_log(mission_id, state_time)

    state = {
        "state_time": state_time.isoformat() + "Z",

        "orbit": {
            "source": "OEM",
            "raw_oem_present": oem is not None
        },

        "attitude": {
            "source": "AEM",
            "raw_aem_present": aem is not None
        },

        "health": telemetry if telemetry else "NO_RECENT_TELEMETRY",

        "mode": telemetry.get("attitude_mode") if telemetry else "UNKNOWN",

        "context": {
            "last_ops_log": ops_log
        },

        "confidence": {
            "orbit": "HIGH" if oem else "LOW",
            "attitude": "HIGH" if aem else "LOW",
            "health": "HIGH" if telemetry else "LOW"
        }
    }

    return state
