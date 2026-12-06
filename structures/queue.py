"""Queue (FIFO) berbasis linked list, dipakai untuk BFS. Representasi: {"front", "rear", "size"}."""
from models.node import new_node


def queue_new():
    return {"front": None, "rear": None, "size": 0}


def queue_len(q):
    return q["size"]


def queue_is_empty(q):
    return q["size"] == 0


def queue_enqueue(q, value):
    node = new_node(value)
    if q["rear"] is None:
        q["front"] = q["rear"] = node
    else:
        q["rear"]["next"] = node
        q["rear"] = node
    q["size"] += 1


def queue_dequeue(q):
    if q["front"] is None:
        raise IndexError("queue kosong")
    node = q["front"]
    q["front"] = node["next"]
    if q["front"] is None:
        q["rear"] = None
    q["size"] -= 1
    return node["value"]
