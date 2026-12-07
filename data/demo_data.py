"""Pembangun dataset dummy untuk demo digital forensik."""

from models.data_model import make_activity, make_device, make_file
from services.project_service import (
    project_add_activity,
    project_add_device,
    project_add_file,
    project_new,
)
from structures.graph import graph_add_relation, graph_add_vertex
from structures.stack import stack_new, stack_push
from structures.tree import bst_insert, bst_new


def _add_account_relation(project, account_id, activity_id):
    graph_add_vertex(project["graph"], account_id)
    graph_add_relation(project["graph"], account_id, activity_id, "menggunakan akun")


def build_example_project():
    """Membuat dataset demo 2 akun, 16 aktivitas, 3 perangkat, dan 4 file."""
    project = project_new()
    project["accounts"] = {
        "ACC01": {"name": "Akun Operasional", "owner": "Pengguna simulasi 01"},
        "ACC02": {"name": "Akun Cadangan", "owner": "Pengguna simulasi 02"},
    }
    project["time_index"] = bst_new()
    project["analysis_stack"] = stack_new()
    project["manual_relations"] = []

    devices = (
        make_device("D01", "Laptop Kerja", "laptop", "Pengguna simulasi 01"),
        make_device("D02", "Ponsel Android", "mobile", "Pengguna simulasi 01"),
        make_device("D03", "Flash Drive", "removable", "Pengguna simulasi 02"),
    )
    for device in devices:
        project_add_device(project, device)

    files = (
        make_file("F01", "browser_history.db", "D01", 512),
        make_file("F02", "chat_export.json", "D02", 128),
        make_file("F03", "photo_042.jpg", "D02", 2048),
        make_file("F04", "backup_archive.zip", "D03", 8192),
    )
    for file_item in files:
        project_add_file(project, file_item)

    sample_activities = (
        ("2026-12-05 09:00", "ACC01", "D01", "access", "F01", "Browser dibuka pada sesi simulasi."),
        ("2026-12-05 09:12", "ACC01", "D01", "create", "F01", "Entri riwayat baru tercatat."),
        ("2026-12-05 09:25", "ACC02", "D02", "open", "F02", "Ekspor percakapan diperiksa."),
        ("2026-12-05 09:38", "ACC01", "D02", "access", "F03", "Metadata foto dilihat."),
        ("2026-12-05 09:51", "ACC02", "D03", "transfer", "F04", "Arsip cadangan dipindahkan."),
        ("2026-12-05 10:03", "ACC01", "D01", "modify", "F01", "Metadata riwayat berubah."),
        ("2026-12-05 10:17", "ACC02", "D02", "create", "F02", "Salinan ekspor dibuat."),
        ("2026-12-05 10:29", "ACC01", "D03", "access", "F04", "Arsip dibuka pada perangkat lepas."),
        ("2026-12-05 10:42", "ACC02", "D01", "open", "F01", "Riwayat browser ditinjau kembali."),
        ("2026-12-05 10:56", "ACC01", "D02", "transfer", "F03", "File foto disalin ke penyimpanan simulasi."),
        ("2026-12-05 11:08", "ACC02", "D03", "modify", "F04", "Metadata arsip diperbarui."),
        ("2026-12-05 11:21", "ACC01", "D01", "delete", "F01", "Entri contoh dihapus dalam simulasi."),
        ("2026-12-05 11:35", "ACC02", "D02", "access", "F03", "Metadata foto diakses kembali."),
        ("2026-12-05 11:48", "ACC01", "D03", "create", "F04", "Catatan arsip baru ditambahkan."),
        ("2026-12-05 12:02", "ACC02", "D01", "transfer", "F01", "Salinan riwayat masuk ke perangkat simulasi."),
        ("2026-12-05 12:16", "ACC01", "D02", "modify", "F02", "Metadata ekspor percakapan diperbarui."),
    )

    for index, (timestamp, account_id, device_id, action, file_id, description) in enumerate(
        sample_activities, start=1
    ):
        event_id = f"E{index:02d}"
        activity = make_activity(
            event_id,
            timestamp,
            device_id,
            action,
            [file_id],
            description,
        )
        activity["account_id"] = account_id
        project_add_activity(project, activity)
        _add_account_relation(project, account_id, event_id)
        bst_insert(project["time_index"], timestamp, activity)

    initial_analysis = (
        "Dataset simulasi dimuat",
        "Kronologi 16 aktivitas diperiksa",
        "Relasi antar-artefak divisualisasikan",
    )
    for entry in initial_analysis:
        stack_push(project["analysis_stack"], entry)

    return project
