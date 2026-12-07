"""
Lapisan layanan yang menggabungkan semua struktur. Validasi di registry
dilakukan lebih dulu, sehingga penambahan yang gagal tidak mengubah apa pun.
"""
from services.artifact_registry import (
    registry_add_activity, registry_add_device, registry_add_file,
    registry_get_activity, registry_new,
)
from structures.array_list import al_len
from structures.graph import (
    graph_add_relation, graph_add_vertex, graph_bfs, graph_dfs,
    graph_has_vertex, graph_neighbors, graph_new,
)
from structures.linked_list import dll_append_sorted, dll_find_node, dll_new, dll_next, dll_prev
from structures.stack import stack_new, stack_push, stack_to_list
from structures.tree import bst_insert, bst_inorder, bst_new, bst_range, bst_search


def project_new():
    return {
        "registry": registry_new(),
        "timeline": bst_new(),       # BST, key = timestamp
        "ordered": dll_new(),        # timeline terurut untuk navigasi
        "graph": graph_new(),        # relasi perangkat-file-aktivitas
        "history": stack_new(),      # riwayat analisis
    }


def project_add_device(p, device):
    registry_add_device(p["registry"], device)
    graph_add_vertex(p["graph"], device["device_id"])
    stack_push(p["history"], f"tambah perangkat {device['device_id']}")


def project_add_file(p, file_item):
    registry_add_file(p["registry"], file_item)
    graph_add_vertex(p["graph"], file_item["file_id"])
    graph_add_relation(p["graph"], file_item["file_id"], file_item["device_id"], "tersimpan di")
    stack_push(p["history"], f"tambah file {file_item['file_id']}")


def project_add_activity(p, act):
    registry_add_activity(p["registry"], act)
    bst_insert(p["timeline"], act["timestamp"], act)
    dll_append_sorted(p["ordered"], act, key=lambda x: x["timestamp"])
    graph_add_vertex(p["graph"], act["activity_id"])
    graph_add_relation(p["graph"], act["activity_id"], act["device_id"], "dilakukan pada")
    for fid in act["file_ids"]:
        graph_add_relation(p["graph"], act["activity_id"], fid, "menyentuh")
    stack_push(p["history"], f"tambah aktivitas {act['activity_id']}")


def project_next_activity_id(p):
    n = al_len(p["registry"]["activities"]) + 1
    while registry_get_activity(p["registry"], f"A{n:03d}") is not None:
        n += 1
    return f"A{n:03d}"


def project_activity_by_id(p, activity_id):
    return registry_get_activity(p["registry"], activity_id)


def project_activities_at(p, timestamp):
    return bst_search(p["timeline"], timestamp)


def project_activities_between(p, start, end):
    return bst_range(p["timeline"], start, end)


def project_chronology(p):
    return bst_inorder(p["timeline"])


def project_navigate(p, activity_id):
    """(aktivitas sebelumnya, aktivitas sesudahnya), None jika ID tidak ada."""
    node = dll_find_node(p["ordered"], lambda a: a["activity_id"] == activity_id)
    if node is None:
        return None
    prev_node = dll_prev(node)
    next_node = dll_next(node)
    return (prev_node["value"] if prev_node else None,
            next_node["value"] if next_node else None)


def project_related(p, artifact_id):
    if not graph_has_vertex(p["graph"], artifact_id):
        return None
    return graph_neighbors(p["graph"], artifact_id)


def project_traverse(p, start, mode="bfs"):
    if mode == "bfs":
        return graph_bfs(p["graph"], start)
    return graph_dfs(p["graph"], start)


def project_recent_history(p, limit=5):
    return stack_to_list(p["history"])[:limit]
