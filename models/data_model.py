"""
Model data simulasi (tanpa class). Setiap data berupa dictionary dengan
pembuat fungsi make_* yang memvalidasi input. Dataset bersifat FIKTIF.
"""
from datetime import datetime

TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M"
VALID_ACTIONS = ("access", "create", "delete", "modify", "open", "transfer")


def is_valid_timestamp(text):
    try:
        datetime.strptime(text, TIMESTAMP_FORMAT)
        return True
    except (TypeError, ValueError):
        return False


def make_device(device_id, name, device_type="laptop", owner=""):
    if not device_id.strip():
        raise ValueError("device_id tidak boleh kosong")
    if not name.strip():
        raise ValueError("nama perangkat tidak boleh kosong")
    return {"device_id": device_id, "name": name,
            "device_type": device_type, "owner": owner}


def make_file(file_id, name, device_id, size_kb=0):
    if not file_id.strip():
        raise ValueError("file_id tidak boleh kosong")
    if not name.strip():
        raise ValueError("nama file tidak boleh kosong")
    if size_kb < 0:
        raise ValueError("ukuran file tidak boleh negatif")
    return {"file_id": file_id, "name": name,
            "device_id": device_id, "size_kb": size_kb}


def make_activity(activity_id, timestamp, device_id, action,
                  file_ids=None, description=""):
    if not activity_id.strip():
        raise ValueError("activity_id tidak boleh kosong")
    if not is_valid_timestamp(timestamp):
        raise ValueError(
            f"timestamp '{timestamp}' tidak valid, gunakan format YYYY-MM-DD HH:MM")
    if action not in VALID_ACTIONS:
        raise ValueError(f"aksi '{action}' tidak dikenal. Pilihan: {list(VALID_ACTIONS)}")
    if not device_id.strip():
        raise ValueError("device_id aktivitas tidak boleh kosong")
    return {"activity_id": activity_id, "timestamp": timestamp,
            "device_id": device_id, "action": action,
            "file_ids": list(file_ids or []), "description": description}
