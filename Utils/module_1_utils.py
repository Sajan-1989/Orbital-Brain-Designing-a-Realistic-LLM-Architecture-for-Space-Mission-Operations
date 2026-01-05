import os
import json
import hashlib
from datetime import datetime

DATA_ROOT = "data"
METADATA_FILE = os.path.join(DATA_ROOT, "metadata_index.json")

def utc_now():
    return datetime.utcnow().isoformat() + "Z"


def ensure_dir(path):
    os.makedirs(path, exist_ok=True)


def checksum(content: bytes):
    return hashlib.sha256(content).hexdigest()


def register_metadata(record):
    if not os.path.exists(METADATA_FILE):
        with open(METADATA_FILE, "w") as f:
            json.dump([], f)

    with open(METADATA_FILE, "r+") as f:
        data = json.load(f)
        data.append(record)
        f.seek(0)
        json.dump(data, f, indent=2)