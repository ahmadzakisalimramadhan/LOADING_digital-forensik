"""
Model data simulasi (tanpa class). Setiap data berupa dictionary dengan
pembuat fungsi make_* yang memvalidasi input. Dataset bersifat FIKTIF.
"""
from datetime import datetime
from math import isfinite

TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M"
VALID_ACTIONS = ("access", "create", "delete", "modify", "open", "transfer")


def _required_text(field, value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} tidak boleh kosong")
    return value.strip()


def is_valid_timestamp(text):
    if not isinstance(text, str):
        return False
    try:
        parsed = datetime.strptime(text, TIMESTAMP_FORMAT)
        return parsed.strftime(TIMESTAMP_FORMAT) == text
    except (TypeError, ValueError):
        return False


def make_device(device_id, name, device_type="laptop", owner=""):
    device_id = _required_text("device_id", device_id)
    name = _required_text("nama perangkat", name)
    device_type = _required_text("jenis perangkat", device_type)
    if not isinstance(owner, str):
        raise ValueError("pemilik perangkat harus berupa teks")
    return {"device_id": device_id, "name": name,
            "device_type": device_type, "owner": owner.strip()}


def make_file(file_id, name, device_id, size_kb=0):
    file_id = _required_text("file_id", file_id)
    name = _required_text("nama file", name)
    device_id = _required_text("device_id file", device_id)
    if (isinstance(size_kb, bool)
            or not isinstance(size_kb, (int, float))
            or (isinstance(size_kb, float) and not isfinite(size_kb))
            or size_kb < 0):
        raise ValueError("ukuran file harus berupa angka non-negatif yang valid")
    return {"file_id": file_id, "name": name,
            "device_id": device_id, "size_kb": size_kb}


def make_activity(activity_id, timestamp, device_id, action,
                  file_ids=None, description=""):
    activity_id = _required_text("activity_id", activity_id)
    device_id = _required_text("device_id aktivitas", device_id)
    if not is_valid_timestamp(timestamp):
        raise ValueError(
            f"timestamp '{timestamp}' tidak valid, gunakan format YYYY-MM-DD HH:MM")
    if not isinstance(action, str):
        raise ValueError("aksi harus berupa teks")
    action = action.strip().lower()
    if action not in VALID_ACTIONS:
        raise ValueError(f"aksi '{action}' tidak dikenal. Pilihan: {list(VALID_ACTIONS)}")
    if file_ids is None:
        file_ids = []
    elif not isinstance(file_ids, (list, tuple)):
        raise ValueError("file_ids harus berupa list atau tuple")
    file_ids = [_required_text("file_id aktivitas", file_id) for file_id in file_ids]
    if len(file_ids) != len(set(file_ids)):
        raise ValueError("file_ids aktivitas tidak boleh duplikat")
    if not isinstance(description, str):
        raise ValueError("deskripsi aktivitas harus berupa teks")
    return {"activity_id": activity_id, "timestamp": timestamp,
            "device_id": device_id, "action": action,
            "file_ids": file_ids, "description": description.strip()}
