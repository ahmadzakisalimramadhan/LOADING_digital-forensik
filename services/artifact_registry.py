"""
Registry perangkat, file, dan aktivitas.
- dict  : metadata perangkat dan file berdasarkan ID
- set   : ID aktivitas unik dan kategori aksi yang ditemukan
- array list : urutan aktivitas
"""
from structures.array_list import al_add, al_find, al_new


def registry_new():
    return {"devices": {}, "files": {}, "activities": al_new(),
            "activity_ids": set(), "action_types": set()}


def registry_add_device(r, device):
    if device["device_id"] in r["devices"]:
        raise ValueError(f"perangkat {device['device_id']} sudah ada")
    r["devices"][device["device_id"]] = device


def registry_get_device(r, device_id):
    return r["devices"].get(device_id)


def registry_add_file(r, file_item):
    if file_item["file_id"] in r["files"]:
        raise ValueError(f"file {file_item['file_id']} sudah ada")
    if file_item["device_id"] not in r["devices"]:
        raise ValueError(
            f"perangkat {file_item['device_id']} belum terdaftar untuk file {file_item['file_id']}")
    r["files"][file_item["file_id"]] = file_item


def registry_get_file(r, file_id):
    return r["files"].get(file_id)


def registry_files_on_device(r, device_id):
    return [f for f in r["files"].values() if f["device_id"] == device_id]


def registry_add_activity(r, act):
    if act["activity_id"] in r["activity_ids"]:
        raise ValueError(f"aktivitas {act['activity_id']} sudah ada")
    if act["device_id"] not in r["devices"]:
        raise ValueError(f"perangkat {act['device_id']} tidak ditemukan")
    for fid in act["file_ids"]:
        if fid not in r["files"]:
            raise ValueError(f"file {fid} tidak ditemukan")
    al_add(r["activities"], act)
    r["activity_ids"].add(act["activity_id"])
    r["action_types"].add(act["action"])


def registry_get_activity(r, activity_id):
    matches = al_find(r["activities"], lambda a: a["activity_id"] == activity_id)
    return matches[0] if matches else None


def registry_activities_on_device(r, device_id):
    return al_find(r["activities"], lambda a: a["device_id"] == device_id)


def registry_action_types(r):
    return sorted(r["action_types"])
