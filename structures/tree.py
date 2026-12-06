"""
Binary Search Tree untuk timeline: key = timestamp, isi = daftar aktivitas.
Representasi: {"root", "count"}.
"""
from models.node import new_bst_node


def bst_new():
    return {"root": None, "count": 0}


def bst_len(t):
    return t["count"]


def bst_insert(t, timestamp, event):
    """True jika timestamp baru dibuat, False jika timestamp sudah ada
    (event hanya ditambahkan ke daftar timestamp itu)."""
    new_key = False
    if t["root"] is None:
        t["root"] = new_bst_node(timestamp)
        new_key = True
    cur = t["root"]
    while timestamp != cur["key"]:
        if timestamp < cur["key"]:
            if cur["left"] is None:
                cur["left"] = new_bst_node(timestamp)
                new_key = True
            cur = cur["left"]
        else:
            if cur["right"] is None:
                cur["right"] = new_bst_node(timestamp)
                new_key = True
            cur = cur["right"]
    cur["events"].append(event)
    t["count"] += 1
    return new_key


def bst_search(t, timestamp):
    """Daftar aktivitas pada timestamp tsb, atau None jika tidak ada."""
    cur = t["root"]
    while cur is not None:
        if timestamp == cur["key"]:
            return list(cur["events"])
        cur = cur["left"] if timestamp < cur["key"] else cur["right"]
    return None


def bst_inorder(t):
    """Semua (timestamp, aktivitas) dalam urutan waktu."""
    out = []
    _inorder(t["root"], out)
    return out


def bst_range(t, start, end):
    """(timestamp, aktivitas) dengan start <= timestamp <= end, terurut waktu."""
    out = []
    _range(t["root"], start, end, out)
    return out


def bst_height(t):
    return _height(t["root"])


def _inorder(node, out):
    if node is None:
        return
    _inorder(node["left"], out)
    for e in node["events"]:
        out.append((node["key"], e))
    _inorder(node["right"], out)


def _range(node, start, end, out):
    if node is None:
        return
    if start < node["key"]:
        _range(node["left"], start, end, out)
    if start <= node["key"] <= end:
        for e in node["events"]:
            out.append((node["key"], e))
    if node["key"] < end:
        _range(node["right"], start, end, out)


def _height(node):
    if node is None:
        return 0
    return 1 + max(_height(node["left"]), _height(node["right"]))
