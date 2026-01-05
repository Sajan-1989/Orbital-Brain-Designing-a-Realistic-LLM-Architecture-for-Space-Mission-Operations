from Ingest_modules.ingest_functions import ingest_state_bundle
from Raw_data.sample_raw_data import generate_sample_states, save_state_profiles, generate_state_lookup


def main():
    sample_states = generate_sample_states()
    state_lookup = generate_state_lookup(sample_states)

    saved_path = save_state_profiles(sample_states)

    records = []
    for sample_state in sample_states:
        records.append(ingest_state_bundle(sample_state))

    if saved_path:
        print(f"State profiles stored at: {saved_path}")

    print(f"Ingested {len(records)} state bundles. Available states: {list(state_lookup.keys())}")

