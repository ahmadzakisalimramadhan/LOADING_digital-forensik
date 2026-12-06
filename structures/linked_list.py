"""
Doubly Linked List untuk timeline (navigasi dua arah).
Representasi: dictionary {"head", "tail", "size"}.
"""
from models.node import new_dnode


def dll_new():
    return {"head": None, "tail": None, "size": 0}


def dll_len(d):
    return d["size"]


def dll_append(d, value):
    node = new_dnode(value)
    if d["tail"] is None:
        d["head"] = d["tail"] = node
    else:
        node["prev"] = d["tail"]
        d["tail"]["next"] = node
        d["tail"] = node
    d["size"] += 1
    return node


def dll_append_sorted(d, value, key=lambda x: x):
    """Sisipkan value agar tetap terurut menurut key.
    Nilai dengan key sama disisipkan SETELAH yang sudah ada."""
    k = key(value)
    cur = d["head"]
    while cur is not None and key(cur["value"]) <= k:
        cur = cur["next"]
    if cur is None:
        return dll_append(d, value)
    node = new_dnode(value)
    node["next"] = cur
    node["prev"] = cur["prev"]
    if cur["prev"] is not None:
        cur["prev"]["next"] = node
    else:
        d["head"] = node
    cur["prev"] = node
    d["size"] += 1
    return node


def dll_find_node(d, predicate):
    cur = d["head"]
    while cur is not None:
        if predicate(cur["value"]):
            return cur
        cur = cur["next"]
    return None


def dll_next(node):
    return node["next"]          # None jika node adalah tail


def dll_prev(node):
    return node["prev"]          # None jika node adalah head


def dll_remove_node(d, node):
    if node["prev"] is not None:
        node["prev"]["next"] = node["next"]
    else:
        d["head"] = node["next"]
    if node["next"] is not None:
        node["next"]["prev"] = node["prev"]
    else:
        d["tail"] = node["prev"]
    d["size"] -= 1
    return node["value"]


def dll_to_list(d):
    out = []
    cur = d["head"]
    while cur is not None:
        out.append(cur["value"])
        cur = cur["next"]
    return out


def dll_reverse_list(d):
    out = []
    cur = d["tail"]
    while cur is not None:
        out.append(cur["value"])
        cur = cur["prev"]
    return out
