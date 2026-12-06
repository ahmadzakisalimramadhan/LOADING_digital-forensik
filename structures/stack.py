"""Stack (LIFO) berbasis linked list. Representasi: {"top", "size"}."""
from models.node import new_node


def stack_new():
    return {"top": None, "size": 0}


def stack_len(s):
    return s["size"]


def stack_is_empty(s):
    return s["size"] == 0


def stack_push(s, value):
    node = new_node(value)
    node["next"] = s["top"]
    s["top"] = node
    s["size"] += 1


def stack_pop(s):
    if s["top"] is None:
        raise IndexError("stack kosong")
    node = s["top"]
    s["top"] = node["next"]
    s["size"] -= 1
    return node["value"]


def stack_peek(s):
    return s["top"]["value"] if s["top"] is not None else None


def stack_to_list(s):
    """Isi stack dari atas ke bawah, tanpa mengubah stack."""
    out = []
    cur = s["top"]
    while cur is not None:
        out.append(cur["value"])
        cur = cur["next"]
    return out
