import json
import os
from datetime import datetime, timedelta


MISSION_ID = "MISSION_ALPHA"
SPACECRAFT_ID = "SC_ALPHA"
SOURCE = "CelesTrak"


STATE_PROFILES = [
    {
        "state_id": "STATE_01_SUNLIT_NOMINAL",
        "minute_offset": 0,
        "attitude_mode": "NADIR_POINTING",
        "battery_voltage": 28.3,
        "battery_current": 1.9,
        "payload_temp_c": 36.1,
        "solar_panel_current": 5.4,
        "reaction_wheel_speed_rpm": 4120,
        "gyro_drift_deg_hr": 0.012,
        "log_note": "Spacecraft entered nominal sunlit operations.",
    },
    {
        "state_id": "STATE_02_DAY_EDGE",
        "minute_offset": 5,
        "attitude_mode": "NADIR_POINTING",
        "battery_voltage": 28.1,
        "battery_current": 2.1,
        "payload_temp_c": 35.7,
        "solar_panel_current": 5.0,
        "reaction_wheel_speed_rpm": 4185,
        "gyro_drift_deg_hr": 0.014,
        "log_note": "Approaching orbital day/night terminator.",
    },
    {
        "state_id": "STATE_03_ECLIPSE_ENTRY",
        "minute_offset": 10,
        "attitude_mode": "INERTIAL_HOLD",
        "battery_voltage": 27.8,
        "battery_current": 2.4,
        "payload_temp_c": 34.2,
        "solar_panel_current": 0.8,
        "reaction_wheel_speed_rpm": 4270,
        "gyro_drift_deg_hr": 0.017,
        "log_note": "Vehicle entering eclipse hold sequence.",
    },
    {
        "state_id": "STATE_04_ECLIPSE_MID",
        "minute_offset": 15,
        "attitude_mode": "INERTIAL_HOLD",
        "battery_voltage": 27.2,
        "battery_current": 2.8,
        "payload_temp_c": 32.6,
        "solar_panel_current": 0.1,
        "reaction_wheel_speed_rpm": 4305,
        "gyro_drift_deg_hr": 0.021,
        "log_note": "Eclipse midpoint, thermal control steady.",
    },
    {
        "state_id": "STATE_05_ECLIPSE_EXIT",
        "minute_offset": 20,
        "attitude_mode": "SUN_ACQUISITION",
        "battery_voltage": 27.9,
        "battery_current": 2.2,
        "payload_temp_c": 33.8,
        "solar_panel_current": 4.6,
        "reaction_wheel_speed_rpm": 4210,
        "gyro_drift_deg_hr": 0.015,
        "log_note": "Solar arrays re-illuminated, recovering power.",
    },
]


def _format_timestamp(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def _build_tle(state_index: int) -> str:
    epoch_suffix = 54791667 + state_index * 37
    drag_term_suffix = 24 + state_index
    b_star = 30508 + state_index * 13

    inclination = 51.6425 + state_index * 0.012
    raan = 40.1234 + state_index * 0.155
    eccentricity = 4497 + state_index * 2
    arg_perigee = 87.3456 + state_index * 0.243
    mean_anomaly = 25.1234 + state_index * 0.187

    line1 = (
        f"1 25544U 98067A   24060.{epoch_suffix:08d}  .000168{drag_term_suffix:02d}  "
        f"00000-0  {b_star:05d}-3 0  9991"
    )
    line2 = (
        "2 25544  "
        f"{inclination:6.4f}  "
        f"{raan:6.4f} "
        f"{eccentricity:07d}  "
        f"{arg_perigee:6.4f}  "
        f"{mean_anomaly:6.4f} 15.50365459"
    )

    return "\n".join(["ISS (ZARYA)", line1, line2])


def _build_oem(state_index: int, timestamp: datetime) -> str:
    timestamp_iso = _format_timestamp(timestamp)
    timestamp_plus = _format_timestamp(timestamp + timedelta(minutes=1))

    position_base = 7000.0 + state_index * 1.4
    velocity_base = 7.50000 + state_index * 0.011

    lines = [
        "CCSDS_OEM_VERS = 2.0",
        f"CREATION_DATE = {timestamp_iso}",
        "OBJECT_NAME = SC_ALPHA",
        "OBJECT_ID = 2025-001A",
        "TIME_SYSTEM = UTC",
        "",
        "META_START",
        "OBJECT_NAME = SC_ALPHA",
        "OBJECT_ID = 2025-001A",
        "REF_FRAME = EME2000",
        "CENTER_NAME = EARTH",
        "META_STOP",
        "",
        "DATA_START",
        (
            f"{timestamp_iso}  "
            f"{position_base:8.3f}  {position_base - 0.420:8.3f}  {position_base + 0.845:8.3f}  "
            f"{velocity_base:8.5f}  {velocity_base + 0.0032:8.5f}  {velocity_base - 0.0021:8.5f}"
        ),
        (
            f"{timestamp_plus}  "
            f"{position_base + 0.095:8.3f}  {position_base - 0.301:8.3f}  {position_base + 0.932:8.3f}  "
            f"{velocity_base + 0.0008:8.5f}  {velocity_base + 0.0039:8.5f}  {velocity_base - 0.0015:8.5f}"
        ),
        "DATA_STOP",
    ]

    return "\n".join(lines)


def _build_aem(state_index: int, timestamp: datetime) -> str:
    timestamp_iso = _format_timestamp(timestamp)
    drift = state_index * 0.0005

    lines = [
        "CCSDS_AEM_VERS = 1.0",
        f"CREATION_DATE = {timestamp_iso}",
        "ORIGINATOR = ORBITAL_BRAIN_POC",
        "",
        "META_START",
        "OBJECT_NAME = SC_ALPHA",
        "OBJECT_ID = 2025-001A",
        "REF_FRAME_A = EME2000",
        "ATTITUDE_DIR = A2B",
        "TIME_SYSTEM = UTC",
        "ATTITUDE_TYPE = QUATERNION",
        "META_STOP",
        "",
        "DATA_START",
    ]

    for step in range(3):
        sample_time = timestamp + timedelta(minutes=step)
        q0 = 0.7071 - 0.0003 * step
        q1 = 0.0000 + drift + 0.0004 * step
        q2 = 0.7071 + 0.0002 * step
        q3 = 0.0000 + drift * 1.7 + 0.0005 * step
        lines.append(
            f"{_format_timestamp(sample_time)}  {q0:0.4f}  {q1:0.4f}  {q2:0.4f}  {q3:0.4f}"
        )

    lines.append("DATA_STOP")
    return "\n".join(lines)


def _default_base_timestamp() -> datetime:
    max_offset = max(profile["minute_offset"] for profile in STATE_PROFILES)
    # Ensure the most recent state aligns with "now" while keeping offsets intact.
    return datetime.utcnow().replace(second=0, microsecond=0) - timedelta(minutes=max_offset)


def save_state_profiles(sample_states, data_root: str = "data") -> str | None:
    if not sample_states:
        return None

    latest_timestamp = sample_states[-1]["timestamp"]
    latest_dt = datetime.fromisoformat(latest_timestamp.replace("Z", ""))

    storage_dir = os.path.join(
        data_root,
        "state_profiles",
        latest_dt.strftime("%Y"),
        latest_dt.strftime("%m"),
        latest_dt.strftime("%d"),
    )
    os.makedirs(storage_dir, exist_ok=True)

    filename = f"states_{latest_dt.strftime('%Y%m%dT%H%M%SZ')}.json"
    file_path = os.path.join(storage_dir, filename)

    with open(file_path, "w") as f:
        json.dump(sample_states, f, indent=2)

    return file_path


def generate_state_lookup(sample_states):
    return {state["state_id"]: state for state in sample_states}


def generate_sample_states(base_timestamp: datetime | None = None):
    base_timestamp = base_timestamp or _default_base_timestamp()

    states = []
    for idx, profile in enumerate(STATE_PROFILES):
        timestamp = base_timestamp + timedelta(minutes=profile["minute_offset"])
        timestamp_iso = _format_timestamp(timestamp)

        tle_text = _build_tle(idx)
        oem_text = _build_oem(idx, timestamp)
        aem_text = _build_aem(idx, timestamp)

        telemetry_dict = {
            "timestamp": timestamp_iso,
            "battery_voltage": profile["battery_voltage"],
            "battery_current": profile["battery_current"],
            "payload_temp_c": profile["payload_temp_c"],
            "attitude_mode": profile["attitude_mode"],
            "solar_panel_current": profile["solar_panel_current"],
            "reaction_wheel_speed_rpm": profile["reaction_wheel_speed_rpm"],
            "gyro_drift_deg_hr": profile["gyro_drift_deg_hr"],
        }

        states.append(
            {
                "mission_id": MISSION_ID,
                "spacecraft_id": SPACECRAFT_ID,
                "source": SOURCE,
                "state_id": profile["state_id"],
                "timestamp": timestamp_iso,
                "tle_text": tle_text,
                "oem_text": oem_text,
                "aem_text": aem_text,
                "telemetry_dict": telemetry_dict,
                "log_text": f"{timestamp_iso} - {profile['log_note']}",
            }
        )

    return states


