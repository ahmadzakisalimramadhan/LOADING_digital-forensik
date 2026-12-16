"""
Graph tak-berarah dengan adjacency list. Representasi: {"adj": {vertex: [(neighbor, label)]}}.
BFS memakai queue, DFS memakai stack (keduanya dibuat sendiri).
"""
from structures.queue import queue_dequeue, queue_enqueue, queue_is_empty, queue_new
from structures.stack import stack_is_empty, stack_new, stack_pop, stack_push


def graph_new():
    return {"adj": {}}


def graph_add_vertex(g, vertex):
    g["adj"].setdefault(vertex, [])


def graph_has_vertex(g, vertex):
    return vertex in g["adj"]


def graph_add_relation(g, a, b, label):
    """Relasi dua arah. Relasi yang sama tidak dicatat dua kali."""
    graph_add_vertex(g, a)
    graph_add_vertex(g, b)
    if (b, label) not in g["adj"][a]:
        g["adj"][a].append((b, label))
    if (a, label) not in g["adj"][b]:
        g["adj"][b].append((a, label))


def graph_neighbors(g, vertex):
    return list(g["adj"].get(vertex, []))


def graph_bfs(g, start):
    """Urutan kunjungan BFS, atau None jika vertex tidak ada."""
    if start not in g["adj"]:
        return None
    visited = {start}
    order = []
    q = queue_new()
    queue_enqueue(q, start)
    while not queue_is_empty(q):
        v = queue_dequeue(q)
        order.append(v)
        for n, _ in g["adj"][v]:
            if n not in visited:
                visited.add(n)
                queue_enqueue(q, n)
    return order


def graph_dfs(g, start):
    """Urutan kunjungan DFS (iteratif), atau None jika vertex tidak ada."""
    if start not in g["adj"]:
        return None
    visited = set()
    order = []
    s = stack_new()
    stack_push(s, start)
    while not stack_is_empty(s):
        v = stack_pop(s)
        if v in visited:
            continue
        visited.add(v)
        order.append(v)
        for n, _ in reversed(g["adj"][v]):
            if n not in visited:
                stack_push(s, n)
    return order
