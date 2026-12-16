"""
Lapisan layanan yang menggabungkan semua struktur. Validasi di registry
dilakukan lebih dulu, sehingga penambahan yang gagal tidak mengubah apa pun.
"""
from services.artifact_registry import (
    registry_add_activity, registry_add_device, registry_add_file,
    registry_get_activity, registry_new,
)
from structures.array_list import al_len, al_to_list
from structures.graph import (
    graph_add_relation, graph_add_vertex, graph_bfs, graph_dfs,
    graph_has_vertex, graph_neighbors, graph_new,
)
from structures.linked_list import (
    dll_append_sorted, dll_find_node, dll_first, dll_last, dll_new, dll_next,
    dll_prev, dll_step, dll_window, dll_to_list,
)
from structures.stack import stack_new, stack_push, stack_to_list
from structures.tree import (
    bst_find_all, bst_insert, bst_inorder, bst_max, bst_min, bst_new, bst_range,
    bst_search,
)


def project_new():
    """Membuat project dengan seluruh struktur data kosong."""
    return {
        "registry": registry_new(),
        "timeline": bst_new(),       # BST, key = timestamp
        "ordered": dll_new(),        # timeline terurut untuk navigasi
        "graph": graph_new(),        # relasi perangkat-file-aktivitas
        "history": stack_new(),      # riwayat analisis
    }


def project_add_device(p, device):
    """Menambahkan perangkat ke project dan graph."""
    registry_add_device(p["registry"], device)
    graph_add_vertex(p["graph"], device["device_id"])
    stack_push(p["history"], f"tambah perangkat {device['device_id']}")


def project_add_file(p, file_item):
    """Menambahkan file ke project dan menghubungkannya ke perangkat."""
    registry_add_file(p["registry"], file_item)
    graph_add_vertex(p["graph"], file_item["file_id"])
    graph_add_relation(p["graph"], file_item["file_id"], file_item["device_id"], "tersimpan di")
    stack_push(p["history"], f"tambah file {file_item['file_id']}")


def project_add_activity(p, act):
    """Menambahkan aktivitas ke timeline, registry, dan graph."""
    account_id = act.get("account_id")
    if account_id and account_id not in p.get("accounts", {}):
        raise ValueError(f"akun {account_id} tidak ditemukan")
    registry_add_activity(p["registry"], act)
    bst_insert(p["timeline"], act["timestamp"], act)
    if "time_index" in p:
        bst_insert(p["time_index"], act["timestamp"], act)
    dll_append_sorted(p["ordered"], act, key=lambda x: x["timestamp"])
    graph_add_vertex(p["graph"], act["activity_id"])
    graph_add_relation(p["graph"], act["activity_id"], act["device_id"], "dilakukan pada")
    for fid in act["file_ids"]:
        graph_add_relation(p["graph"], act["activity_id"], fid, "menyentuh")
    if account_id:
        graph_add_relation(p["graph"], account_id, act["activity_id"], "menggunakan akun")
    stack_push(p["history"], f"tambah aktivitas {act['activity_id']}")


def project_next_activity_id(p):
    """Mencari ID aktivitas berikutnya yang belum digunakan."""
    activities = al_to_list(p["registry"]["activities"])
    if not activities:
        return "A001"

    prefix_counts = {}
    numbers_by_prefix = {}
    for activity in activities:
        activity_id = str(activity["activity_id"])
        prefix = "".join(char for char in activity_id if char.isalpha()) or "A"
        suffix = "".join(char for char in activity_id if char.isdigit())
        prefix_counts[prefix] = prefix_counts.get(prefix, 0) + 1
        if suffix.isdigit():
            numbers_by_prefix.setdefault(prefix, []).append(int(suffix))

    prefix = max(prefix_counts, key=prefix_counts.get) if prefix_counts else "A"
    n = max(numbers_by_prefix.get(prefix, [0])) + 1
    candidate = f"{prefix}{n:03d}"
    while registry_get_activity(p["registry"], candidate) is not None:
        n += 1
        candidate = f"{prefix}{n:03d}"
    return candidate


def project_activity_by_id(p, activity_id):
    """Mencari aktivitas berdasarkan ID."""
    return registry_get_activity(p["registry"], activity_id)


def project_activities_at(p, timestamp):
    """Mengembalikan aktivitas pada timestamp tertentu."""
    return bst_search(p["timeline"], timestamp)


def project_activities_between(p, start, end):
    """Mengembalikan aktivitas dalam rentang timestamp inklusif."""
    return bst_range(p["timeline"], start, end)


def project_chronology(p):
    """Mengembalikan semua aktivitas dengan urutan kronologis."""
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
    """Mengembalikan tetangga graph untuk artefak yang dikenal."""
    if not graph_has_vertex(p["graph"], artifact_id):
        return None
    return graph_neighbors(p["graph"], artifact_id)


def project_traverse(p, start, mode="bfs"):
    """Menelusuri graph menggunakan BFS atau DFS."""
    if mode == "bfs":
        return graph_bfs(p["graph"], start)
    return graph_dfs(p["graph"], start)


def project_recent_history(p, limit=5):
    """Mengembalikan riwayat analisis terbaru sesuai batas."""
    return stack_to_list(p["history"])[:limit]


def project_earliest(p):
    """Mengembalikan timestamp paling awal beserta aktivitasnya."""
    return bst_min(p["timeline"])


def project_latest(p):
    """Mengembalikan timestamp paling akhir beserta aktivitasnya."""
    return bst_max(p["timeline"])


def project_nearest_before(p, ts):
    """Mengembalikan kelompok aktivitas terdekat sebelum timestamp."""
    current = p["timeline"]["root"]
    candidate = None
    while current is not None:
        if current["key"] < ts:
            candidate = current
            current = current["right"]
        else:
            current = current["left"]
    if candidate is None:
        return None
    return candidate["key"], list(candidate["events"])


def project_nearest_after(p, ts):
    """Mengembalikan kelompok aktivitas terdekat sesudah timestamp."""
    current = p["timeline"]["root"]
    candidate = None
    while current is not None:
        if current["key"] > ts:
            candidate = current
            current = current["left"]
        else:
            current = current["right"]
    if candidate is None:
        return None
    return candidate["key"], list(candidate["events"])


def project_first_activity(p):
    """Mengembalikan aktivitas pertama pada DLL atau None."""
    return dll_first(p["ordered"])


def project_last_activity(p):
    """Mengembalikan aktivitas terakhir pada DLL atau None."""
    return dll_last(p["ordered"])


def project_navigate_step(p, activity_id, steps):
    """Mengambil aktivitas setelah bergerak sejumlah langkah dari ID."""
    node = dll_find_node(
        p["ordered"], lambda activity: activity["activity_id"] == activity_id
    )
    if node is None:
        return None
    target = dll_step(node, steps)
    return target["value"] if target is not None else None


def project_window(p, activity_id, before=2, after=2):
    """Mengambil jendela aktivitas sekitar ID atau None jika tak ditemukan."""
    node = dll_find_node(
        p["ordered"], lambda activity: activity["activity_id"] == activity_id
    )
    if node is None:
        return None
    return dll_window(node, before, after)


def project_filter_activities(p, action=None, device_id=None, file_id=None):
    """Memfilter aktivitas dengan semua kriteria yang diberikan."""
    activities = dll_to_list(p["ordered"])
    return [
        activity for activity in activities
        if (action is None or activity["action"] == action)
        and (device_id is None or activity["device_id"] == device_id)
        and (file_id is None or file_id in activity["file_ids"])
    ]


def project_search_text(p, keyword):
    """Mencari keyword tanpa membedakan kapitalisasi pada aktivitas."""
    normalized = keyword.strip().casefold()
    if not normalized:
        return []
    matches = bst_find_all(
        p["timeline"],
        lambda activity: any(
            normalized in str(value).casefold()
            for value in (
                activity["activity_id"], activity["timestamp"],
                activity["device_id"], activity["action"],
                activity["file_ids"], activity["description"],
            )
        ),
    )
    return [activity for _, activity in matches]
