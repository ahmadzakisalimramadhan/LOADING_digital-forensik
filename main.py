"""Program utama: menu CLI Digital Forensic Timeline Simulator (simulasi)."""

from data.sample_dataset import load_sample
from models.data_model import VALID_ACTIONS, is_valid_timestamp, make_activity
from services.artifact_registry import registry_get_device
from services.project_service import (
    project_activities_at, project_activities_between, project_activity_by_id,
    project_add_activity, project_chronology, project_navigate, project_new,
    project_next_activity_id, project_recent_history, project_related, project_traverse,
)

MENU = """
========== DIGITAL FORENSIC TIMELINE SIMULATOR (SIMULASI) ==========
1. Muat dataset simulasi
2. Tambah aktivitas
3. Tampilkan kronologi (urut waktu)
4. Cari aktivitas berdasarkan ID
5. Cari aktivitas berdasarkan waktu (tepat)
6. Cari aktivitas berdasarkan rentang waktu
7. Navigasi timeline (sebelum/sesudah)
8. Telusuri relasi artefak (BFS/DFS)
9. Riwayat analisis terakhir
0. Keluar
"""


def ask(prompt, allow_empty=False):
    while True:
        value = input(prompt).strip()
        if value or allow_empty:
            return value
        print("  Input tidak boleh kosong.")


def ask_timestamp(prompt):
    while True:
        raw = ask(f"{prompt} (YYYY-MM-DD HH:MM): ")
        if is_valid_timestamp(raw):
            return raw
        print("  Format waktu salah. Contoh: 2026-11-10 09:00")


def ask_action():
    print("  Pilihan aksi:", ", ".join(sorted(VALID_ACTIONS)))
    while True:
        action = ask("  Aksi: ").lower()
        if action in VALID_ACTIONS:
            return action
        print("  Aksi tidak dikenal.")


def print_activity(timestamp, act):
    files = ", ".join(act["file_ids"]) if act["file_ids"] else "-"
    print(f"  [{timestamp}] {act['activity_id']} | {act['device_id']} | {act['action']} | "
          f"file: {files} | {act['description']}")


def do_load(project):
    try:
        print(f"  Dataset dimuat: {load_sample(project)} aktivitas.")
    except ValueError as e:
        print(f"  Gagal memuat (mungkin sudah dimuat): {e}")


def do_add(project):
    device_id = ask("  Device ID: ")
    if registry_get_device(project["registry"], device_id) is None:
        print("  Perangkat tidak ditemukan.")
        return
    raw_files = ask("  File ID (pisahkan koma, kosongkan jika tidak ada): ", allow_empty=True)
    file_ids = [f.strip() for f in raw_files.split(",") if f.strip()]
    timestamp = ask_timestamp("  Waktu")
    action = ask_action()
    description = ask("  Deskripsi: ", allow_empty=True)
    new_id = project_next_activity_id(project)
    try:
        project_add_activity(project, make_activity(
            new_id, timestamp, device_id, action, file_ids, description))
        print(f"  Aktivitas {new_id} ditambahkan.")
    except ValueError as e:
        print(f"  Gagal: {e}")


def do_chronology(project):
    rows = project_chronology(project)
    if not rows:
        print("  Timeline kosong.")
        return
    for ts, act in rows:
        print_activity(ts, act)


def do_find_id(project):
    act = project_activity_by_id(project, ask("  ID aktivitas: "))
    if act is None:
        print("  Aktivitas tidak ditemukan.")
    else:
        print_activity(act["timestamp"], act)


def do_find_time(project):
    timestamp = ask_timestamp("  Waktu")
    rows = project_activities_at(project, timestamp)
    if rows is None:
        print(f"  Tidak ada aktivitas pada {timestamp}.")
        return
    for act in rows:
        print_activity(timestamp, act)


def do_find_range(project):
    start = ask_timestamp("  Mulai")
    end = ask_timestamp("  Selesai")
    if start > end:
        print("  Waktu mulai harus sebelum waktu selesai.")
        return
    rows = project_activities_between(project, start, end)
    if not rows:
        print("  Tidak ada aktivitas pada rentang tersebut.")
        return
    for ts, act in rows:
        print_activity(ts, act)


def do_navigate(project):
    result = project_navigate(project, ask("  ID aktivitas: "))
    if result is None:
        print("  Aktivitas tidak ditemukan.")
        return
    prev_act, next_act = result
    print("  Sebelumnya:", end=" ")
    if prev_act:
        print_activity(prev_act["timestamp"], prev_act)
    else:
        print("(tidak ada)")
    print("  Sesudahnya:", end=" ")
    if next_act:
        print_activity(next_act["timestamp"], next_act)
    else:
        print("(tidak ada)")


def do_relations(project):
    artifact = ask("  ID perangkat/file/aktivitas: ")
    neighbors = project_related(project, artifact)
    if neighbors is None:
        print("  ID tidak ditemukan di graph.")
        return
    if not neighbors:
        print("  Belum ada relasi.")
    for n, label in neighbors:
        print(f"  - {artifact} {label} {n}")
    mode = ask("  Mode penelusuran (bfs/dfs) [bfs]: ", allow_empty=True).lower() or "bfs"
    if mode not in ("bfs", "dfs"):
        print("  Mode tidak dikenal, memakai bfs.")
        mode = "bfs"
    print(f"  Urutan {mode.upper()}: {' -> '.join(project_traverse(project, artifact, mode))}")


def do_history(project):
    items = project_recent_history(project, 5)
    if not items:
        print("  Belum ada riwayat.")
        return
    for i, item in enumerate(items, 1):
        print(f"  {i}. {item}")


HANDLERS = {
    "1": do_load, "2": do_add, "3": do_chronology, "4": do_find_id,
    "5": do_find_time, "6": do_find_range, "7": do_navigate,
    "8": do_relations, "9": do_history,
}


def main():
    project = project_new()
    print(MENU)
    try:
        while True:
            choice = input("Pilih menu: ").strip()
            if choice == "0":
                print("Keluar. Sampai jumpa.")
                break
            handler = HANDLERS.get(choice)
            if handler is None:
                print("  Pilihan tidak valid.")
                continue
            handler(project)
    except (EOFError, KeyboardInterrupt):
        print("\nInput dihentikan. Keluar.")


if __name__ == "__main__":
    main()
