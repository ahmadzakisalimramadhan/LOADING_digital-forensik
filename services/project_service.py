"""
Lapisan layanan prosedural untuk pencatatan dan pencarian data forensik.
"""
from services.artifact_registry import (
    registry_add_activity, registry_add_device, registry_add_file,
    registry_get_activity, registry_new,
)


def project_new():
    return {
        "registry": registry_new(),
        "timeline": {},
        "ordered": [],
        "graph": {},
        "history": [],
    }


def _add_vertex(project, vertex_id):
    project["graph"].setdefault(vertex_id, {})


def _add_relation(project, left_id, right_id, relation):
    _add_vertex(project, left_id)
    _add_vertex(project, right_id)
    project["graph"][left_id].setdefault(right_id, set()).add(relation)
    project["graph"][right_id].setdefault(left_id, set()).add(relation)


def project_add_device(p, device):
    registry_add_device(p["registry"], device)
    _add_vertex(p, device["device_id"])
    p["history"].append(f"tambah perangkat {device['device_id']}")


def project_add_file(p, file_item):
    registry_add_file(p["registry"], file_item)
    _add_relation(p, file_item["file_id"], file_item["device_id"], "tersimpan di")
    p["history"].append(f"tambah file {file_item['file_id']}")


def project_add_activity(p, act):
    registry_add_activity(p["registry"], act)
    p["timeline"].setdefault(act["timestamp"], []).append(act)
    p["ordered"].append(act)
    p["ordered"].sort(key=lambda item: item["timestamp"])
    _add_vertex(p, act["activity_id"])
    _add_relation(p, act["activity_id"], act["device_id"], "dilakukan pada")
    for fid in act["file_ids"]:
        _add_relation(p, act["activity_id"], fid, "menyentuh")
    p["history"].append(f"tambah aktivitas {act['activity_id']}")


def project_next_activity_id(p):
    n = len(p["registry"]["activities"]) + 1
    while registry_get_activity(p["registry"], f"A{n:03d}") is not None:
        n += 1
    return f"A{n:03d}"


def project_activity_by_id(p, activity_id):
    return registry_get_activity(p["registry"], activity_id)


def project_activities_at(p, timestamp):
    return list(p["timeline"].get(timestamp, []))


def project_activities_between(p, start, end):
    if start > end:
        return []
    return [
        activity
        for timestamp in sorted(p["timeline"])
        if start <= timestamp <= end
        for activity in p["timeline"][timestamp]
    ]


def project_chronology(p):
    return list(p["ordered"])


def project_navigate(p, activity_id):
    """(aktivitas sebelumnya, aktivitas sesudahnya), None jika ID tidak ada."""
    for index, activity in enumerate(p["ordered"]):
        if activity["activity_id"] == activity_id:
            previous = p["ordered"][index - 1] if index > 0 else None
            following = p["ordered"][index + 1] if index + 1 < len(p["ordered"]) else None
            return previous, following
    return None


def project_related(p, artifact_id):
    if artifact_id not in p["graph"]:
        return None
    return [
        {"id": neighbor_id, "relations": sorted(relations)}
        for neighbor_id, relations in p["graph"][artifact_id].items()
    ]


def project_traverse(p, start, mode="bfs"):
    if mode not in ("bfs", "dfs"):
        raise ValueError("mode traversal harus 'bfs' atau 'dfs'")
    if start not in p["graph"]:
        raise KeyError(f"vertex {start} tidak ditemukan")
    visited = set()
    pending = [start]
    order = []
    while pending:
        vertex_id = pending.pop(0) if mode == "bfs" else pending.pop()
        if vertex_id in visited:
            continue
        visited.add(vertex_id)
        order.append(vertex_id)
        neighbors = list(p["graph"][vertex_id])
        pending.extend(neighbors if mode == "bfs" else reversed(neighbors))
    return order


def project_recent_history(p, limit=5):
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 0:
        raise ValueError("limit harus berupa integer non-negatif")
    return list(reversed(p["history"][-limit:])) if limit else []
