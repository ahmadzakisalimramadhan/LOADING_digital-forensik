"""Pembuat node untuk struktur berbasis pointer (dictionary)."""


def new_node(value):
    """Node Single Linked List dan Stack."""
    return {"value": value, "next": None}


def new_dnode(value):
    """Node Doubly Linked List: punya prev dan next."""
    return {"value": value, "prev": None, "next": None}


def new_bst_node(key):
    """Node BST. Satu timestamp bisa menampung beberapa aktivitas (daftar events)."""
    return {"key": key, "events": [], "left": None, "right": None}

