"""
Doubly Linked List untuk timeline (navigasi dua arah).
Representasi: dictionary {"head", "tail", "size"}.
"""
from models.node import new_dnode


def dll_new():
    """Membuat doubly linked list kosong."""
    return {"head": None, "tail": None, "size": 0}


def dll_len(d):
    """Mengembalikan jumlah elemen list."""
    return d["size"]


def dll_append(d, value):
    """Menambahkan nilai di akhir list."""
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
    if d["tail"] is None or key(d["tail"]["value"]) <= k:
        return dll_append(d, value)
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
    """Mencari node pertama yang nilainya memenuhi predikat."""
    cur = d["head"]
    while cur is not None:
        if predicate(cur["value"]):
            return cur
        cur = cur["next"]
    return None


def dll_is_empty(d):
    """Memeriksa apakah list tidak memiliki elemen."""
    return d["size"] == 0


def dll_first(d):
    """Mengembalikan nilai elemen pertama atau None."""
    return d["head"]["value"] if d["head"] is not None else None


def dll_last(d):
    """Mengembalikan nilai elemen terakhir atau None."""
    return d["tail"]["value"] if d["tail"] is not None else None


def dll_find_all(d, predicate):
    """Mengembalikan semua nilai yang memenuhi predikat."""
    result = []
    cur = d["head"]
    while cur is not None:
        if predicate(cur["value"]):
            result.append(cur["value"])
        cur = cur["next"]
    return result


def dll_get_at(d, index):
    """Mengambil nilai berdasarkan indeks dari ujung list terdekat."""
    size = d["size"]
    if index < 0:
        index += size
    if index < 0 or index >= size:
        return None

    if index <= size - index - 1:
        cur = d["head"]
        steps = index
        direction = "next"
    else:
        cur = d["tail"]
        steps = size - index - 1
        direction = "prev"
    for _ in range(steps):
        cur = cur[direction]
    return cur["value"]


def dll_next(node):
    """Mengembalikan node sesudahnya atau None."""
    return node["next"]          # None jika node adalah tail


def dll_prev(node):
    """Mengembalikan node sebelumnya atau None."""
    return node["prev"]          # None jika node adalah head


def dll_step(node, steps):
    """Bergerak sejumlah langkah maju atau mundur dari node."""
    direction = "next" if steps >= 0 else "prev"
    for _ in range(abs(steps)):
        if node is None:
            return None
        node = node[direction]
    return node


def dll_window(node, before, after):
    """Mengambil nilai node dan tetangganya dalam jendela terpotong."""
    if node is None:
        return []
    previous_values = []
    current = node["prev"]
    for _ in range(max(0, before)):
        if current is None:
            break
        previous_values.append(current["value"])
        current = current["prev"]
    previous_values.reverse()

    result = previous_values + [node["value"]]
    current = node["next"]
    for _ in range(max(0, after)):
        if current is None:
            break
        result.append(current["value"])
        current = current["next"]
    return result


def dll_remove_node(d, node):
    """Menghapus node dari list dan mengembalikan nilainya."""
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
    """Mengubah list menjadi list Python berurutan."""
    out = []
    cur = d["head"]
    while cur is not None:
        out.append(cur["value"])
        cur = cur["next"]
    return out


def dll_reverse_list(d):
    """Mengubah list menjadi list Python dengan urutan terbalik."""
    out = []
    cur = d["tail"]
    while cur is not None:
        out.append(cur["value"])
        cur = cur["prev"]
    return out
