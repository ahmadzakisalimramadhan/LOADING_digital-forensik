
"""
Binary Search Tree untuk Timeline
"""

from models.node import new_bst_node


def bst_new():
    """Membuat BST kosong."""
    return {
        "root": None,
        "count": 0
    }


def bst_len(t):
    """Mengembalikan jumlah seluruh event."""
    return t["count"]


def bst_insert(t, timestamp, event):
    """Memasukkan event ke dalam BST berdasarkan timestamp."""
    if t["root"] is None:
        t["root"] = new_bst_node(timestamp)
        t["root"]["events"].append(event)
        t["count"] += 1
        return True

    current = t["root"]

    while True:
        if timestamp == current["key"]:
            current["events"].append(event)
            t["count"] += 1
            return False

        side = "left" if timestamp < current["key"] else "right"

        if current[side] is None:
            current[side] = new_bst_node(timestamp)
            current[side]["events"].append(event)
            t["count"] += 1
            return True

        current = current[side]


def bst_search(t, timestamp):
    """Mencari dan menyalin event pada timestamp tertentu."""
    current = t["root"]

    while current is not None:
        if timestamp == current["key"]:
            return list(current["events"])

        current = current["left"] if timestamp < current["key"] else current["right"]

    return None


def bst_inorder(t):
    """Mengembalikan seluruh pasangan timestamp dan event secara terurut."""
    result = []
    stack = []
    current = t["root"]

    while stack or current is not None:
        while current is not None:
            stack.append(current)
            current = current["left"]

        current = stack.pop()

        for event in current["events"]:
            result.append((current["key"], event))

        current = current["right"]

    return result


def bst_range(t, start, end):
    """Mencari event dalam rentang inklusivo tanpa menelusuri cabang lain."""
    if start > end:
        return []

    result = []
    stack = []
    current = t["root"]
    while stack or current is not None:
        while current is not None:
            if current["key"] >= start:
                stack.append(current)
                current = current["left"]
            else:
                current = current["right"]

        if not stack:
            break
        current = stack.pop()
        if current["key"] > end:
            break
        for event in current["events"]:
            result.append((current["key"], event))
        current = current["right"]
    return result


def bst_height(t):
    """Menghitung tinggi BST secara iteratif per level."""
    if t["root"] is None:
        return 0

    queue = [t["root"]]
    head = 0
    height = 0
    while head < len(queue):
        level_end = len(queue)
        while head < level_end:
            node = queue[head]
            head += 1
            if node["left"] is not None:
                queue.append(node["left"])
            if node["right"] is not None:
                queue.append(node["right"])
        height += 1
    return height


def bst_is_empty(t):
    """Memeriksa apakah BST tidak memiliki node."""
    return t["root"] is None


def bst_contains(t, timestamp):
    """Memeriksa keberadaan timestamp dalam BST."""
    current = t["root"]
    while current is not None:
        if timestamp == current["key"]:
            return True
        current = current["left"] if timestamp < current["key"] else current["right"]
    return False


def bst_min(t):
    """Mengembalikan timestamp terkecil beserta salinan daftar event."""
    current = t["root"]
    if current is None:
        return None
    while current["left"] is not None:
        current = current["left"]
    return current["key"], list(current["events"])


def bst_max(t):
    """Mengembalikan timestamp terbesar beserta salinan daftar event."""
    current = t["root"]
    if current is None:
        return None
    while current["right"] is not None:
        current = current["right"]
    return current["key"], list(current["events"])


def bst_floor(t, target):
    """Mencari timestamp terbesar yang kurang dari atau sama dengan target."""
    current = t["root"]
    candidate = None
    while current is not None:
        if current["key"] <= target:
            candidate = current
            current = current["right"]
        else:
            current = current["left"]
    if candidate is None:
        return None
    return candidate["key"], list(candidate["events"])


def bst_ceiling(t, target):
    """Mencari timestamp terkecil yang lebih dari atau sama dengan target."""
    current = t["root"]
    candidate = None
    while current is not None:
        if current["key"] >= target:
            candidate = current
            current = current["left"]
        else:
            current = current["right"]
    if candidate is None:
        return None
    return candidate["key"], list(candidate["events"])


def bst_find_all(t, predicate):
    """Mengembalikan pasangan waktu dan event yang memenuhi predikat."""
    result = []
    stack = []
    current = t["root"]
    while stack or current is not None:
        while current is not None:
            stack.append(current)
            current = current["left"]
        current = stack.pop()
        for event in current["events"]:
            if predicate(event):
                result.append((current["key"], event))
        current = current["right"]
    return result
