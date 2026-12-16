"""
Pengujian tanpa class. Jalankan dari folder project:
    python tests/test_all.py
Setiap fungsi yang berawalan test_ dijalankan. Gagal jika ada assert yang salah
atau pengecualian yang tidak diharapkan.
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.sample_dataset import ACTIVITIES, load_sample  # noqa: E402
from models.data_model import make_activity, make_device, make_file  # noqa: E402
from services.artifact_registry import (  # noqa: E402
    registry_add_activity, registry_add_device, registry_add_file,
    registry_get_activity, registry_get_device, registry_get_file,
    registry_new, registry_activities_on_device, registry_action_types,
)
from services.project_service import (  # noqa: E402
    project_activities_at, project_activities_between, project_activity_by_id,
    project_add_activity, project_add_device, project_add_file, project_chronology,
    project_earliest, project_filter_activities, project_first_activity,
    project_last_activity, project_latest, project_navigate,
    project_navigate_step, project_nearest_after, project_nearest_before,
    project_new, project_next_activity_id, project_recent_history, project_related,
    project_search_text, project_traverse, project_window,
)
from structures.array_list import (  # noqa: E402
    al_add, al_get, al_len, al_new, al_remove, al_to_list, al_update,
)
from structures.graph import (  # noqa: E402
    graph_add_relation, graph_bfs, graph_dfs, graph_has_vertex, graph_neighbors, graph_new,
)
from structures.linked_list import (  # noqa: E402
    dll_append, dll_append_sorted, dll_find_all, dll_find_node, dll_first,
    dll_get_at, dll_is_empty, dll_last, dll_new, dll_next, dll_prev,
    dll_remove_node, dll_reverse_list, dll_step, dll_to_list, dll_window,
)
from structures.queue import queue_dequeue, queue_enqueue, queue_is_empty, queue_new  # noqa: E402
from structures.stack import (  # noqa: E402
    stack_is_empty, stack_new, stack_peek, stack_pop, stack_push,
)
from structures.tree import (  # noqa: E402
    bst_ceiling, bst_contains, bst_find_all, bst_floor, bst_height, bst_insert,
    bst_inorder, bst_is_empty, bst_len, bst_max, bst_min, bst_new, bst_range,
    bst_search,
)


def expect_error(exc_type, fn, *args):
    try:
        fn(*args)
    except exc_type:
        return
    raise AssertionError(f"{fn.__name__} seharusnya memunculkan {exc_type.__name__}")


def build_registry():
    r = registry_new()
    registry_add_device(r, make_device("D01", "Laptop Analis", "laptop", "Analis A"))
    registry_add_file(r, make_file("F01", "laporan.docx", "D01", 120))
    return r


# ---------- Array List ----------
def test_add_get_and_resize():
    al = al_new(capacity=2)
    for i in range(5):
        al_add(al, i * 10)
    assert al_len(al) == 5
    assert al_get(al, 4) == 40


def test_update_and_remove_shift_elements():
    al = al_new()
    for x in ["a", "b", "c"]:
        al_add(al, x)
    al_update(al, 1, "B")
    assert al_remove(al, 0) == "a"
    assert al_to_list(al) == ["B", "c"]


def test_index_out_of_range():
    al = al_new()
    expect_error(IndexError, al_get, al, 0)
    al_add(al, "x")
    expect_error(IndexError, al_get, al, 3)


# ---------- Model ----------
def test_invalid_timestamp_rejected():
    expect_error(ValueError, make_activity, "A1", "09.00", "D01", "create")


def test_invalid_action_rejected():
    expect_error(ValueError, make_activity, "A1", "2026-11-10 09:00", "D01", "hack")


def test_empty_device_name_rejected():
    expect_error(ValueError, make_device, "D01", "   ")


def test_negative_size_rejected():
    expect_error(ValueError, make_file, "F01", "x.txt", "D01", -1)


# ---------- Registry (Dictionary + Set) ----------
def test_file_needs_existing_device():
    r = registry_new()
    expect_error(ValueError, registry_add_file, r, make_file("F01", "x.txt", "D99"))


def test_duplicate_ids_rejected():
    r = build_registry()
    expect_error(ValueError, registry_add_device, r, make_device("D01", "Duplikat"))
    expect_error(ValueError, registry_add_file, r, make_file("F01", "dup.txt", "D01"))


def test_scenario_from_panduan():
    """Skenario panduan: A 09.00 membuat F01, B 09.15 mengubah F01 pada D01."""
    r = build_registry()
    registry_add_activity(r, make_activity("A", "2026-11-10 09:00", "D01", "create", ["F01"]))
    registry_add_activity(r, make_activity("B", "2026-11-10 09:15", "D01", "modify", ["F01"]))
    assert al_len(r["activities"]) == 2
    assert registry_get_activity(r, "B")["action"] == "modify"
    assert registry_action_types(r) == ["create", "modify"]
    assert len(registry_activities_on_device(r, "D01")) == 2
    assert [f["file_id"] for f in r["files"].values() if f["device_id"] == "D01"] == ["F01"]


def test_activity_with_unknown_file_rejected():
    r = build_registry()
    act = make_activity("A", "2026-11-10 09:00", "D01", "open", ["F99"])
    expect_error(ValueError, registry_add_activity, r, act)


def test_duplicate_activity_id_rejected():
    r = build_registry()
    registry_add_activity(r, make_activity("A", "2026-11-10 09:00", "D01", "open"))
    act = make_activity("A", "2026-11-10 10:00", "D01", "open")
    expect_error(ValueError, registry_add_activity, r, act)


def test_missing_lookup_returns_none():
    r = build_registry()
    assert registry_get_activity(r, "X") is None
    assert registry_get_device(r, "D99") is None
    assert registry_get_file(r, "F99") is None


# ---------- Doubly Linked List ----------
def test_append_sorted_keeps_order():
    d = dll_new()
    for x in [5, 1, 3, 3, 9]:
        dll_append_sorted(d, x)
    assert dll_to_list(d) == [1, 3, 3, 5, 9]


def test_prev_and_next_navigation():
    d = dll_new()
    for x in ["a", "b", "c"]:
        dll_append(d, x)
    b = dll_find_node(d, lambda v: v == "b")
    assert dll_prev(b)["value"] == "a"
    assert dll_next(b)["value"] == "c"
    assert dll_next(d["tail"]) is None
    assert dll_prev(d["head"]) is None


def test_remove_head_and_tail():
    d = dll_new()
    for x in [1, 2, 3]:
        dll_append(d, x)
    dll_remove_node(d, d["head"])
    dll_remove_node(d, d["tail"])
    assert dll_to_list(d) == [2]
    assert d["head"] is d["tail"]


def test_reverse_iteration():
    d = dll_new()
    for x in [1, 2, 3]:
        dll_append(d, x)
    assert dll_reverse_list(d) == [3, 2, 1]


def test_dll_empty_ends_find_all_and_get_at():
    d = dll_new()
    assert dll_is_empty(d)
    assert dll_first(d) is None
    assert dll_last(d) is None
    assert dll_get_at(d, 0) is None
    for value in [10, 20, 30, 40]:
        dll_append(d, value)
    assert not dll_is_empty(d)
    assert dll_first(d) == 10
    assert dll_last(d) == 40
    assert dll_find_all(d, lambda value: value >= 20) == [20, 30, 40]
    assert [dll_get_at(d, index) for index in (0, 1, 2, 3)] == [10, 20, 30, 40]
    assert [dll_get_at(d, index) for index in (-1, -2, -3, -4)] == [40, 30, 20, 10]
    assert dll_get_at(d, 4) is None
    assert dll_get_at(d, -5) is None


def test_dll_sorted_inserts_at_head_middle_and_tail():
    d = dll_new()
    for value in [3, 1, 5, 2, 4]:
        dll_append_sorted(d, value)
    assert dll_to_list(d) == [1, 2, 3, 4, 5]

    tied = dll_new()
    first = {"key": 2, "label": "first"}
    second = {"key": 2, "label": "second"}
    dll_append_sorted(tied, first, key=lambda value: value["key"])
    dll_append_sorted(tied, second, key=lambda value: value["key"])
    assert dll_to_list(tied) == [first, second]


def test_dll_step_and_window_at_edges():
    d = dll_new()
    nodes = [dll_append(d, value) for value in ["a", "b", "c", "d"]]
    assert dll_step(nodes[1], 2) is nodes[3]
    assert dll_step(nodes[2], -2) is nodes[0]
    assert dll_step(nodes[3], 1) is None
    assert dll_step(nodes[0], -1) is None
    assert dll_window(nodes[0], 2, 2) == ["a", "b", "c"]
    assert dll_window(nodes[3], 2, 2) == ["b", "c", "d"]
    assert dll_window(nodes[2], 1, 1) == ["b", "c", "d"]


def test_dll_removing_last_node_restores_empty_state():
    d = dll_new()
    node = dll_append(d, "only")
    assert dll_remove_node(d, node) == "only"
    assert dll_is_empty(d)
    assert d["head"] is None
    assert d["tail"] is None


# ---------- Stack ----------
def test_lifo_order():
    s = stack_new()
    stack_push(s, "x")
    stack_push(s, "y")
    assert stack_peek(s) == "y"
    assert stack_pop(s) == "y"
    assert stack_pop(s) == "x"
    assert stack_is_empty(s)


def test_empty_stack():
    s = stack_new()
    assert stack_peek(s) is None
    expect_error(IndexError, stack_pop, s)


# ---------- Queue ----------
def test_fifo_order():
    q = queue_new()
    queue_enqueue(q, 1)
    queue_enqueue(q, 2)
    assert queue_dequeue(q) == 1
    assert queue_dequeue(q) == 2
    assert queue_is_empty(q)


def test_dequeue_empty_raises():
    expect_error(IndexError, queue_dequeue, queue_new())


# ---------- BST ----------
def build_bst():
    t = bst_new()
    bst_insert(t, "2026-11-10 09:00", "A")
    bst_insert(t, "2026-11-10 08:30", "B")
    bst_insert(t, "2026-11-10 09:15", "C")
    return t


def test_inorder_is_sorted_by_time():
    keys = [k for k, _ in bst_inorder(build_bst())]
    assert keys == ["2026-11-10 08:30", "2026-11-10 09:00", "2026-11-10 09:15"]


def test_duplicate_timestamp_groups_events():
    t = build_bst()
    assert bst_insert(t, "2026-11-10 09:00", "D") is False
    assert bst_search(t, "2026-11-10 09:00") == ["A", "D"]
    assert bst_len(t) == 4


def test_search_found_and_missing():
    t = build_bst()
    assert bst_search(t, "2026-11-10 09:15") == ["C"]
    assert bst_search(t, "2026-11-10 12:00") is None


def test_range_search_inclusive():
    rows = bst_range(build_bst(), "2026-11-10 08:30", "2026-11-10 09:00")
    assert [e for _, e in rows] == ["B", "A"]


def test_height():
    assert bst_height(build_bst()) == 2
    assert bst_height(bst_new()) == 0


def test_bst_height_handles_deep_tree():
    tree = bst_new()
    for timestamp in range(1100):
        bst_insert(tree, timestamp, timestamp)

    assert bst_height(tree) == 1100
    assert bst_inorder(tree)[-1] == (1099, 1099)
    assert bst_range(tree, 1098, 1099) == [(1098, 1098), (1099, 1099)]


def test_bst_range_matches_brute_force_for_101_random_keys():
    random.seed(11)
    minutes = random.sample(range(1440), 101)
    tree = bst_new()
    expected = []
    for minute in minutes:
        timestamp = f"2026-11-10 {minute // 60:02d}:{minute % 60:02d}"
        bst_insert(tree, timestamp, minute)
        expected.append((timestamp, minute))

    start_minute, end_minute = 300, 1000
    start = f"2026-11-10 {start_minute // 60:02d}:{start_minute % 60:02d}"
    end = f"2026-11-10 {end_minute // 60:02d}:{end_minute % 60:02d}"
    brute_force = sorted(
        (timestamp, event) for timestamp, event in expected
        if start <= timestamp <= end
    )
    assert bst_range(tree, start, end) == brute_force
    assert bst_range(tree, end, start) == []


def test_bst_bounds_empty_and_extreme_targets():
    empty = bst_new()
    assert bst_is_empty(empty)
    assert not bst_contains(empty, "2026-11-10 09:00")
    assert bst_min(empty) is None
    assert bst_max(empty) is None
    assert bst_floor(empty, "2026-11-10 09:00") is None
    assert bst_ceiling(empty, "2026-11-10 09:00") is None

    tree = build_bst()
    earliest = ("2026-11-10 08:30", ["B"])
    middle = ("2026-11-10 09:00", ["A"])
    latest = ("2026-11-10 09:15", ["C"])
    assert not bst_is_empty(tree)
    assert bst_contains(tree, middle[0])
    assert not bst_contains(tree, "2026-11-10 10:00")
    assert bst_min(tree) == earliest
    assert bst_max(tree) == latest
    assert bst_floor(tree, middle[0]) == middle
    assert bst_ceiling(tree, middle[0]) == middle
    assert bst_floor(tree, "2026-11-10 09:05") == middle
    assert bst_ceiling(tree, "2026-11-10 09:05") == latest
    assert bst_floor(tree, "2026-11-10 08:00") is None
    assert bst_ceiling(tree, "2026-11-10 10:00") is None


def test_bst_range_duplicates_and_search_copy():
    tree = bst_new()
    bst_insert(tree, "2026-11-10 09:00", "A")
    bst_insert(tree, "2026-11-10 09:00", "B")
    rows = bst_range(tree, "2026-11-10 09:00", "2026-11-10 09:00")
    assert rows == [
        ("2026-11-10 09:00", "A"),
        ("2026-11-10 09:00", "B"),
    ]
    events = bst_search(tree, "2026-11-10 09:00")
    events.append("not stored")
    assert bst_search(tree, "2026-11-10 09:00") == ["A", "B"]


def test_bst_find_all_preserves_timestamp_order():
    tree = build_bst()
    assert bst_find_all(tree, lambda event: event in ("A", "C")) == [
        ("2026-11-10 09:00", "A"),
        ("2026-11-10 09:15", "C"),
    ]


# ---------- Graph ----------
def build_graph():
    g = graph_new()
    graph_add_relation(g, "D01", "A", "dilakukan pada")
    graph_add_relation(g, "A", "F01", "menyentuh")
    graph_add_relation(g, "D01", "B", "dilakukan pada")
    return g


def test_relation_is_undirected():
    g = build_graph()
    assert ("D01", "dilakukan pada") in graph_neighbors(g, "A")
    assert ("A", "dilakukan pada") in graph_neighbors(g, "D01")


def test_duplicate_relation_not_added():
    g = build_graph()
    graph_add_relation(g, "D01", "A", "dilakukan pada")
    graph_add_relation(g, "A", "D01", "dilakukan pada")
    assert len(graph_neighbors(g, "D01")) == 2


def test_bfs_order():
    assert graph_bfs(build_graph(), "D01") == ["D01", "A", "B", "F01"]


def test_dfs_order():
    assert graph_dfs(build_graph(), "D01") == ["D01", "A", "F01", "B"]


def test_missing_vertex():
    g = build_graph()
    assert graph_bfs(g, "X") is None
    assert graph_dfs(g, "X") is None
    assert not graph_has_vertex(g, "X")


# ---------- Integrasi ----------
def loaded_project():
    p = project_new()
    load_sample(p)
    return p


def test_sample_loads_all_activities():
    p = loaded_project()
    assert al_len(p["registry"]["activities"]) == len(ACTIVITIES)
    assert bst_len(p["timeline"]) == len(ACTIVITIES)
    assert len(dll_to_list(p["ordered"])) == len(ACTIVITIES)


def test_duplicate_timestamp_returns_both():
    rows = project_activities_at(loaded_project(), "2026-11-10 09:00")
    assert {a["activity_id"] for a in rows} == {"A003", "A004"}


def test_chronology_is_sorted():
    keys = [ts for ts, _ in project_chronology(loaded_project())]
    assert keys == sorted(keys)


def test_navigate_prev_next():
    prev_act, next_act = project_navigate(loaded_project(), "A005")
    assert prev_act["activity_id"] == "A004"
    assert next_act["activity_id"] == "A006"


def test_navigate_edges_and_missing():
    p = loaded_project()
    first, _ = project_navigate(p, "A001")
    assert first is None
    _, last = project_navigate(p, "A016")
    assert last is None
    assert project_navigate(p, "X999") is None


def test_project_earliest_latest_nearest_and_end_activities():
    p = loaded_project()
    earliest = project_earliest(p)
    latest = project_latest(p)
    assert earliest[0] == "2026-11-10 08:30"
    assert [activity["activity_id"] for activity in earliest[1]] == ["A001"]
    assert latest[0] == "2026-11-10 11:30"
    assert [activity["activity_id"] for activity in latest[1]] == ["A016"]
    assert project_nearest_before(p, "2026-11-10 09:00")[0] == "2026-11-10 08:45"
    assert project_nearest_after(p, "2026-11-10 09:00")[0] == "2026-11-10 09:15"
    assert project_nearest_before(p, "2026-11-10 08:30") is None
    assert project_nearest_after(p, "2026-11-10 11:30") is None
    assert project_first_activity(p)["activity_id"] == "A001"
    assert project_last_activity(p)["activity_id"] == "A016"


def test_project_navigation_step_and_window():
    p = loaded_project()
    assert project_navigate_step(p, "A005", 2)["activity_id"] == "A007"
    assert project_navigate_step(p, "A005", -2)["activity_id"] == "A003"
    assert project_navigate_step(p, "A001", -1) is None
    assert project_navigate_step(p, "missing", 1) is None
    assert [activity["activity_id"] for activity in project_window(p, "A001")] == [
        "A001", "A002", "A003",
    ]
    assert [activity["activity_id"] for activity in project_window(
        p, "A016", before=1, after=2
    )] == ["A015", "A016"]
    assert project_window(p, "missing") is None


def test_project_filter_combines_all_criteria():
    p = loaded_project()
    matches = project_filter_activities(
        p, action="access", device_id="D02", file_id="F02"
    )
    assert [activity["activity_id"] for activity in matches] == ["A002", "A006"]
    assert project_filter_activities(
        p, action="create", device_id="D01", file_id="F03"
    )[0]["activity_id"] == "A005"


def test_project_search_text_is_case_insensitive_and_ordered():
    p = loaded_project()
    matches = project_search_text(p, "KAS")
    assert [activity["activity_id"] for activity in matches] == ["A001", "A003", "A009"]
    assert project_search_text(p, "") == []
    assert project_search_text(p, "   ") == []


def test_project_bst_and_dll_timeline_order_match():
    p = loaded_project()
    bst_ids = [activity["activity_id"] for _, activity in project_chronology(p)]
    dll_ids = [activity["activity_id"] for activity in dll_to_list(p["ordered"])]
    assert bst_ids == dll_ids


def test_range_search():
    rows = project_activities_between(loaded_project(), "2026-11-10 09:00", "2026-11-10 09:20")
    assert [a["activity_id"] for _, a in rows] == ["A003", "A004", "A005", "A006"]


def test_graph_links_device_file_activity():
    p = loaded_project()
    assert "F01" in [n for n, _ in project_related(p, "A001")]
    assert "D01" in [n for n, _ in project_related(p, "F01")]
    reach_d01 = project_traverse(p, "D01", "bfs")
    assert "A001" in reach_d01
    assert "F05" not in reach_d01            # F05 ada di D03, komponen terpisah
    reach_d03 = project_traverse(p, "D03", "dfs")
    assert "F05" in reach_d03 and "A014" in reach_d03


def test_next_activity_id_is_unused():
    assert project_next_activity_id(loaded_project()) == "A017"


def test_failed_add_leaves_structures_unchanged():
    p = loaded_project()
    before = (bst_len(p["timeline"]), len(dll_to_list(p["ordered"])),
              len(project_related(p, "D01")))
    bad = make_activity("A999", "2026-11-10 12:00", "D99", "open")
    expect_error(ValueError, project_add_activity, p, bad)
    after = (bst_len(p["timeline"]), len(dll_to_list(p["ordered"])),
             len(project_related(p, "D01")))
    assert before == after
    assert bst_search(p["timeline"], "2026-11-10 12:00") is None


def test_recent_history():
    recent = project_recent_history(loaded_project(), 3)
    assert len(recent) == 3
    assert recent[0] == "tambah aktivitas A016"


def test_related_missing_returns_none():
    assert project_related(loaded_project(), "X") is None


def show_data():
    print("\n" + "=" * 70)
    print("                 DATA HASIL PENGUJIAN")
    print("=" * 70)

    # 1. ARRAY LIST
    print("\n[1] ARRAY LIST")
    al = al_new()
    for value in [10, 20, 30, 40, 50]:
        al_add(al, value)

    print("Isi Array List :", al_to_list(al))
    print("Jumlah elemen  :", al_len(al))
    print("Elemen indeks 2:", al_get(al, 2))

    # 2. MODEL DAN REGISTRY
    print("\n[2] REGISTRY - DEVICE, FILE, ACTIVITY")
    r = build_registry()

    registry_add_activity(
        r, make_activity(
            "A001", "2026-11-10 09:00",
            "D01", "create", ["F01"]
        )
    )
    registry_add_activity(
        r, make_activity(
            "A002", "2026-11-10 09:15",
            "D01", "modify", ["F01"]
        )
    )

    print("\nDevice:")
    for device in r["devices"].values():
        print(" ", device)

    print("\nFile:")
    for file_data in r["files"].values():
        print(" ", file_data)

    print("\nActivity:")
    for activity in al_to_list(r["activities"]):
        print(" ", activity)

    print("\nAction Types:", registry_action_types(r))

    # 3. DOUBLY LINKED LIST
    print("\n[3] DOUBLY LINKED LIST")
    dll = dll_new()
    for value in [10, 20, 30, 40, 50]:
        dll_append(dll, value)

    print("Urutan maju   :", dll_to_list(dll))
    print("Urutan mundur :", dll_reverse_list(dll))

    # 4. STACK
    print("\n[4] STACK (LIFO)")
    stack = stack_new()
    for value in ["Data A", "Data B", "Data C"]:
        stack_push(stack, value)

    print("Elemen teratas:", stack_peek(stack))
    print("Isi saat pop  :")
    while not stack_is_empty(stack):
        print(" ", stack_pop(stack))

    # 5. QUEUE
    print("\n[5] QUEUE (FIFO)")
    queue = queue_new()
    for value in ["Data A", "Data B", "Data C"]:
        queue_enqueue(queue, value)

    print("Urutan dequeue:")
    while not queue_is_empty(queue):
        print(" ", queue_dequeue(queue))

    # 6. BINARY SEARCH TREE
    print("\n[6] BINARY SEARCH TREE")
    tree = build_bst()

    print("Inorder:")
    for timestamp, activity_id in bst_inorder(tree):
        print(f"  {timestamp} -> {activity_id}")

    print("Jumlah node  :", bst_len(tree))
    print("Tinggi pohon :", bst_height(tree))
    print(
        "Pencarian    :",
        bst_search(tree, "2026-11-10 09:00")
    )

    # 7. GRAPH
    print("\n[7] GRAPH")
    graph = build_graph()

    print("Vertex D01:")
    print("  Tetangga:", graph_neighbors(graph, "D01"))
    print("BFS:", graph_bfs(graph, "D01"))
    print("DFS:", graph_dfs(graph, "D01"))

    # 8. INTEGRASI PROJECT
    print("\n[8] DATA INTEGRASI PROJECT")
    project = loaded_project()

    print("Jumlah aktivitas:",
          al_len(project["registry"]["activities"]))

    print("\nKronologi aktivitas:")
    for timestamp, activity in project_chronology(project):
        print(
            f"  {timestamp} -> "
            f"{activity['activity_id']} | "
            f"{activity['action']} | "
            f"{activity['device_id']}"
        )

    print("\nAktivitas pada timestamp 09:00:")
    rows = project_activities_at(
        project, "2026-11-10 09:00"
    )
    for activity in rows:
        print(" ", activity)

    print("\nNavigasi aktivitas A005:")
    previous, next_activity = project_navigate(project, "A005")
    print("Sebelumnya:", previous)
    print("Berikutnya:", next_activity)

    print("\nRelasi A001:")
    print(project_related(project, "A001"))

    print("\nBFS dari D01:")
    print(project_traverse(project, "D01", "bfs"))

    print("\nDFS dari D03:")
    print(project_traverse(project, "D03", "dfs"))

    print("\nRiwayat terbaru:")
    for history in project_recent_history(project, 3):
        print(" ", history)

    print("\nID aktivitas berikutnya:",
          project_next_activity_id(project))

    print("\n" + "=" * 70)
    print("               SELESAI MENAMPILKAN DATA")
    print("=" * 70)


def run():
    # Pengelompokan kategori pengujian
    categories = {
        "Array List": [],
        "Model": [],
        "Registry (Dictionary + Set)": [],
        "Doubly Linked List": [],
        "Stack": [],
        "Queue": [],
        "BST": [],
        "Graph": [],
        "Integrasi": [],
    }

    
    # Mengambil semua fungsi test_ secara otomatis
    tests = [
        (name, fn)
        for name, fn in globals().items()
        if name.startswith("test_") and callable(fn)
    ]

    results = []
    failed = []

    # Menentukan kategori berdasarkan nama fungsi
    for name, fn in tests:
        if name in ["test_add_get_and_resize",
                    "test_update_and_remove_shift_elements",
                    "test_index_out_of_range"]:
            category = "Array List"

        elif name.startswith("test_invalid_") or \
             name.startswith("test_empty_device") or \
             name.startswith("test_negative_size"):
            category = "Model"

        elif name.startswith(("test_file_", "test_duplicate_",
                              "test_scenario_", "test_activity_",
                              "test_missing_lookup")):
            category = "Registry (Dictionary + Set)"

        elif name.startswith("test_dll_"):
            category = "Doubly Linked List"

        elif name.startswith(("test_append_", "test_prev_",
                              "test_remove_", "test_reverse_")):
            category = "Doubly Linked List"

        elif name.startswith(("test_lifo_", "test_empty_stack")):
            category = "Stack"

        elif name.startswith(("test_fifo_", "test_dequeue_")):
            category = "Queue"

        elif name.startswith(("test_inorder_", "test_duplicate_timestamp",
                              "test_search_", "test_range_search_inclusive",
                              "test_height", "test_bst_")):
            category = "BST"

        elif name.startswith("test_project_"):
            category = "Integrasi"

        elif name.startswith(("test_relation_", "test_duplicate_relation",
                              "test_bfs_", "test_dfs_", "test_missing_vertex")):
            category = "Graph"

        else:
            category = "Integrasi"

        categories[category].append((name, fn))

    print("=" * 65)
    print("             HASIL PENGUJIAN PROJECT")
    print("=" * 65)

    # Menjalankan pengujian berdasarkan kategori
    for category, category_tests in categories.items():
        print(f"\n--- {category} ---")

        for name, fn in category_tests:
            try:
                fn()
                print(f"ok    {name}")
                results.append((name, True))
            except Exception as e:
                print(f"GAGAL {name}: {e!r}")
                results.append((name, False))
                failed.append(name)

    show_data()
    # Menghitung hasil
    total = len(results)
    passed = total - len(failed)
    percentage = (passed / total * 100) if total else 0

    print("\n" + "=" * 65)
    print("                  TEST SUMMARY")
    print("=" * 65)

    print(f"Total pengujian : {total}")
    print(f"Lulus           : {passed}")
    print(f"Gagal           : {len(failed)}")
    print(f"Keberhasilan    : {percentage:.1f}%")

    if failed:
        print("\nPengujian yang gagal:")
        for name in failed:
            print(f"- {name}")
        print("\nSTATUS: PENGUJIAN GAGAL")
    else:
        print("\nSTATUS: SEMUA PENGUJIAN BERHASIL")

    print("=" * 65)

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(run())

