"""
Array List buatan sendiri. Representasi: dictionary dengan
"data" (list Python sebagai larik mentah), "size", dan "capacity".
Kapasitas bertambah dua kali lipat saat penuh.
"""


def al_new(capacity=4):
    cap = max(1, capacity)
    return {"data": [None] * cap, "size": 0, "capacity": cap}


def al_len(al):
    return al["size"]


def al_is_empty(al):
    return al["size"] == 0


def _al_resize(al):
    new_data = [None] * (al["capacity"] * 2)
    for i in range(al["size"]):
        new_data[i] = al["data"][i]
    al["data"] = new_data
    al["capacity"] *= 2


def _al_check_index(al, index):
    if al["size"] == 0:
        raise IndexError("list kosong")
    if not isinstance(index, int) or index < 0 or index >= al["size"]:
        raise IndexError(f"indeks {index} di luar rentang 0..{al['size'] - 1}")


def al_add(al, item):
    if al["size"] == al["capacity"]:
        _al_resize(al)
    al["data"][al["size"]] = item
    al["size"] += 1


def al_get(al, index):
    _al_check_index(al, index)
    return al["data"][index]


def al_update(al, index, item):
    _al_check_index(al, index)
    al["data"][index] = item


def al_remove(al, index):
    _al_check_index(al, index)
    removed = al["data"][index]
    for i in range(index, al["size"] - 1):
        al["data"][i] = al["data"][i + 1]
    al["size"] -= 1
    al["data"][al["size"]] = None
    return removed


def al_to_list(al):
    out = []
    for i in range(al["size"]):
        out.append(al["data"][i])
    return out


def al_find(al, predicate):
    """Semua item yang memenuhi predicate (pencarian linear)."""
    return [item for item in al_to_list(al) if predicate(item)]
