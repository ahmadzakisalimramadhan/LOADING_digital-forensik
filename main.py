"""Entrypoint Digital Forensic Timeline Simulator."""

import argparse
import csv
from collections import deque
import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import ttk

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from matplotlib.path import Path
from matplotlib.patches import PathPatch

from data.demo_data import build_example_project
from data.sample_dataset import load_sample
from models.data_model import VALID_ACTIONS, is_valid_timestamp, make_activity
from services.artifact_registry import (
    registry_get_activity,
    registry_get_device,
)
from services.project_service import (
    project_activities_at, project_activities_between, project_activity_by_id,
    project_add_activity, project_chronology, project_navigate, project_new,
    project_navigate_step, project_next_activity_id, project_recent_history, project_related, project_traverse,
)
from structures.array_list import al_to_list
from structures.graph import graph_add_relation
from structures.stack import stack_new, stack_pop, stack_push, stack_to_list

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


class ForensicWorkbench:
    APP_BG = "#0B1120"
    SURFACE = "#111C2E"
    SURFACE_SOFT = "#17243A"
    INK = "#F1F5F9"
    MUTED = "#94A3B8"
    BORDER = "#26364F"
    NAVY = "#111C2E"
    BLUE = "#3B82F6"
    TEAL = "#14B8A6"
    ACTION_COLORS = {
        "access": "#14B8A6",
        "create": "#10B981",
        "open": "#3B82F6",
        "modify": "#F59E0B",
        "transfer": "#8B5CF6",
        "delete": "#EF4444",
    }

    def __init__(self, root):
        self.root = root
        self.project = build_example_project()
        self.node_positions = {}
        self.graph_canvas = None
        self.graph_figure = None
        self.selected_node = "D01"
        self.active_path = []
        self.active_edges = []
        self.hovered_node = None
        self.animation_job = None
        self.zoom_level = 1.0
        self.dark_mode = True
        self.current_page_key = "graph"
        self.SUCCESS_BG = "#0D3437"
        self.WARNING_BG = "#332A18"
        self.WARNING_FG = "#FCD34D"
        self.DANGER_BG = "#3B1D26"
        self.DANGER_FG = "#EF4444"

        root.title("Digital Forensic Timeline Simulator - Forensic Workbench")
        root.geometry("1360x820")
        root.minsize(1040, 680)
        root.configure(bg=self.APP_BG)
        self.build_app_menu()
        self.style = ttk.Style(root)
        self.style.theme_use("clam")
        self.style.configure(
            "Treeview",
            background=self.SURFACE,
            fieldbackground=self.SURFACE,
            foreground=self.INK,
            borderwidth=0,
            rowheight=34,
            font=("Segoe UI", 9),
        )
        self.style.configure(
            "Treeview.Heading",
            background="#f0f1ee",
            foreground="#667372",
            relief="flat",
            font=("Segoe UI", 8, "bold"),
            padding=(10, 9),
        )
        self.style.map("Treeview", background=[("selected", self.BLUE)],
                       foreground=[("selected", "#ffffff")])
        self.style.configure(
            "TCombobox",
            fieldbackground=self.SURFACE,
            background=self.SURFACE,
            foreground=self.INK,
            arrowcolor=self.BLUE,
            padding=5,
            focuscolor=self.TEAL,
        )
        self.style.configure("Vertical.TScrollbar", troughcolor=self.SURFACE_SOFT,
                             background=self.BORDER, bordercolor=self.SURFACE,
                             arrowcolor=self.MUTED)
        self.style.map(
            "TCombobox",
            fieldbackground=[("readonly", self.SURFACE)],
            foreground=[("readonly", self.INK)],
        )

        shell = tk.Frame(root, bg=self.APP_BG)
        shell.pack(fill="both", expand=True)
        sidebar = tk.Frame(shell, bg=self.NAVY, width=220)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        tk.Label(
            sidebar,
            text="FORENSIC ATLAS",
            justify="left",
            fg="#ffffff",
            bg=self.NAVY,
            font=("Segoe UI", 17, "bold"),
        ).pack(anchor="w", padx=22, pady=(22, 2))
        tk.Label(
            sidebar,
            text="SIMULATION WORKSPACE",
            fg="#8fa9c1",
            bg=self.NAVY,
            font=("Segoe UI", 7, "bold"),
        ).pack(anchor="w", padx=22, pady=(0, 22))
        tk.Frame(sidebar, bg="#2b4058", height=1).pack(fill="x", padx=16, pady=(0, 14))

        self.nav_items = {}
        nav_options = (
            ("graph", "Graf Relasi", "Ctrl+1"),
            ("timeline", "Timeline", "Ctrl+2"),
            ("bst", "Indeks Waktu", "Ctrl+3"),
            ("history", "Jejak Analisis (Stack)", "Ctrl+4"),
        )
        for key, label, number in nav_options:
            item = tk.Frame(sidebar, bg=self.NAVY, cursor="hand2")
            item.pack(fill="x", padx=10, pady=3)
            icon = tk.Canvas(item, width=20, height=20, bg=self.NAVY,
                             highlightthickness=0)
            icon.pack(side="left", padx=(11, 9), pady=10)
            self.draw_nav_icon(icon, key)
            label_widget = tk.Label(item, text=label, fg="#bdcbd8", bg=self.NAVY,
                                    font=("Segoe UI", 9, "bold"))
            label_widget.pack(side="left", pady=10)
            shortcut = tk.Label(item, text=number, fg="#8398ad", bg=self.NAVY,
                                font=("Segoe UI", 7))
            shortcut.pack(side="right", padx=8)
            for widget in (item, icon, label_widget, shortcut):
                widget.bind("<Button-1>", lambda _event, page_key=key: self.show_page(page_key))
                widget.bind("<Enter>", lambda _event, page_key=key: self.hover_nav(page_key, True))
                widget.bind("<Leave>", lambda _event, page_key=key: self.hover_nav(page_key, False))
            self.nav_items[key] = (item, icon, label_widget, shortcut)

        footer = tk.Frame(sidebar, bg="#19334f", padx=12, pady=10)
        footer.pack(side="bottom", fill="x", padx=12, pady=16)
        tk.Label(footer, text="SIMULATION MODE", fg="#a9bbce", bg="#19334f",
                 font=("Segoe UI", 7, "bold")).pack(anchor="w")
        tk.Label(footer, text="FICTIONAL DATA ONLY", fg="#6be0c3", bg="#19334f",
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(4, 8))
        self.theme_button = tk.Button(
            footer,
            text="Use light theme",
            command=self.toggle_theme,
            bg="#24445f",
            fg="#ffffff",
            activebackground="#315b78",
            activeforeground="#ffffff",
            relief="flat",
            font=("Segoe UI", 8),
            cursor="hand2",
        )
        self.theme_button.pack(fill="x", ipady=4)

        main_area = tk.Frame(shell, bg=self.APP_BG)
        main_area.pack(side="left", fill="both", expand=True)
        header = tk.Frame(main_area, bg=self.SURFACE, padx=24, pady=11)
        header.pack(fill="x")
        title_block = tk.Frame(header, bg=self.SURFACE)
        title_block.pack(side="left", fill="x", expand=True)
        logo = tk.Canvas(title_block, width=34, height=38, bg=self.SURFACE,
                         highlightthickness=0)
        logo.pack(side="left", padx=(0, 10))
        logo.create_polygon(17, 2, 29, 7, 27, 22, 17, 34, 7, 22, 5, 7,
                            outline=self.TEAL, fill="", width=2)
        logo.create_line(17, 9, 17, 21, fill=self.BLUE, width=2)
        logo.create_oval(14, 23, 20, 29, fill=self.TEAL, outline="")
        tk.Label(
            title_block,
            text="DIGITAL FORENSIC TIMELINE SIMULATOR",
            fg=self.INK,
            bg=self.SURFACE,
            font=("Segoe UI", 13, "bold"),
        ).pack(anchor="w")
        self.breadcrumb_label = title_block.winfo_children()[-1]
        tk.Label(
            title_block,
            text="FORENSIC WORKBENCH   ·   CASE SIM-2026-12",
            fg=self.MUTED,
            bg=self.SURFACE,
            font=("Segoe UI", 8, "bold"),
        ).pack(anchor="w", pady=(3, 0))

        actions = tk.Frame(header, bg=self.SURFACE)
        actions.pack(side="right")
        self.search_button = tk.Button(
            actions,
            text="Search   Ctrl+K",
            command=self.open_command_palette,
            bg=self.SURFACE_SOFT,
            fg=self.INK,
            activebackground="#e9eff6",
            relief="flat",
            font=("Segoe UI", 8),
            padx=12,
            pady=7,
            cursor="hand2",
        )
        self.search_button.pack(side="left", padx=(0, 7))
        self.search_button.bind(
            "<Enter>", lambda _event: self.search_button.configure(bg=self.BORDER)
        )
        self.search_button.bind(
            "<Leave>", lambda _event: self.search_button.configure(bg=self.SURFACE_SOFT)
        )
        tk.Button(
            actions,
            text="Components",
            command=self.open_component_sheet,
            bg=self.SURFACE,
            fg=self.MUTED,
            activebackground=self.SURFACE_SOFT,
            relief="flat",
            font=("Segoe UI", 8, "bold"),
            padx=10,
            pady=7,
            cursor="hand2",
        ).pack(side="left")

        notice = tk.Frame(main_area, bg=self.WARNING_BG, padx=15, pady=7)
        notice.pack(fill="x", padx=18, pady=(9, 0))
        tk.Label(notice, text="[ SIMULATION MODE ]", fg="#956500", bg=self.WARNING_BG,
                 font=("Segoe UI", 8, "bold")).pack(side="left")
        tk.Label(notice, text="CATATAN: Seluruh data, sistem, dan bukti pada workspace ini bersifat simulasi.",
                 fg=self.WARNING_FG, bg=self.WARNING_BG, font=("Segoe UI", 8)).pack(side="left", padx=10)

        tab_strip = tk.Frame(main_area, bg=self.APP_BG)
        tab_strip.pack(fill="x", padx=18, pady=(8, 0))
        self.top_tabs = {}
        tab_options = (
            ("timeline", "1. Timeline & Artefak (DLL)"),
            ("graph", "2. Graph Relasi Artefak (BFS/DFS)"),
            ("bst", "3. Indeks Waktu (BST)"),
            ("history", "4. Jejak Analisis (Stack)"),
        )
        for key, label in tab_options:
            tab = tk.Button(
                tab_strip,
                text=label,
                command=lambda page_key=key: self.show_page(page_key),
                bg=self.SURFACE_SOFT,
                fg=self.MUTED,
                activebackground=self.BORDER,
                activeforeground=self.INK,
                relief="flat",
                font=("Segoe UI", 8, "bold"),
                padx=12,
                pady=9,
                cursor="hand2",
            )
            tab.pack(side="left", fill="x", expand=True, padx=(0, 4))
            self.top_tabs[key] = tab
            tab.bind(
                "<Enter>",
                lambda _event, button=tab: button.configure(bg=self.BORDER),
            )
            tab.bind(
                "<Leave>",
                lambda _event, button=tab, page_key=key: button.configure(
                    bg="#1b4f7a" if self.current_page_key == page_key
                    else self.SURFACE_SOFT
                ),
            )

        self.metric_labels = {}
        metrics = (
            ("Aktivitas", lambda: len(al_to_list(self.project["registry"]["activities"])), "#14B8A6", (2, 3, 2, 5, 4, 6)),
            ("Perangkat", lambda: len(self.project["registry"]["devices"]), "#3B82F6", (2, 2, 3, 2, 3, 3)),
            ("File Artefak", lambda: len(self.project["registry"]["files"]), "#10B981", (1, 3, 2, 4, 3, 4)),
            ("Log Analisis", lambda: len(stack_to_list(self.project["analysis_stack"])), "#F59E0B", (1, 1, 2, 2, 3, 3)),
        )
        metric_row = tk.Frame(main_area, bg=self.APP_BG)
        metric_row.pack(fill="x", padx=18, pady=(10, 12))
        for label, getter, color, spark_values in metrics:
            card = tk.Frame(metric_row, bg=self.SURFACE, padx=14, pady=11,
                            highlightbackground=self.BORDER, highlightthickness=1)
            card.pack(side="left", fill="x", expand=True, padx=(0, 9))
            stat_header = tk.Frame(card, bg=self.SURFACE)
            stat_header.pack(fill="x")
            icon = tk.Canvas(stat_header, width=34, height=34, bg=self.SURFACE,
                             highlightthickness=0)
            icon.pack(side="left", padx=(0, 10))
            self.draw_metric_icon(icon, label, color)
            value = tk.Label(stat_header, text=str(getter()), fg=self.INK, bg=self.SURFACE,
                             font=("Segoe UI", 22, "bold"))
            value.pack(side="left", anchor="center")
            tk.Label(card, text=label.upper(), fg=self.MUTED, bg=self.SURFACE,
                     font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(6, 0))
            spark = tk.Canvas(card, width=78, height=26, bg=self.SURFACE,
                              highlightthickness=0)
            spark.place(relx=1.0, rely=1.0, anchor="se")
            self.draw_sparkline(spark, color, spark_values)
            self.metric_labels[label] = (value, getter)

        self.workspace = tk.Frame(main_area, bg=self.APP_BG)
        self.workspace.pack(fill="both", expand=True, padx=18, pady=(2, 14))
        self.timeline_tab = tk.Frame(self.workspace, bg=self.SURFACE)
        self.graph_tab = tk.Frame(self.workspace, bg=self.SURFACE)
        self.bst_tab = tk.Frame(self.workspace, bg=self.SURFACE)
        self.history_tab = tk.Frame(self.workspace, bg=self.SURFACE)
        self.pages = {
            "timeline": self.timeline_tab,
            "graph": self.graph_tab,
            "bst": self.bst_tab,
            "history": self.history_tab,
        }
        self.current_page = None

        self.build_timeline_tab()
        self.build_graph_tab()
        self.build_bst_tab()
        self.build_history_tab()
        self.draw_graph()
        self.inspect_node(self.selected_node)
        self.show_page("graph")
        self.traverse_graph("bfs")
        root.bind_all("<Control-k>", lambda _event: self.open_command_palette())
        root.bind_all("<Control-Key-1>", lambda _event: self.show_page("graph"))
        root.bind_all("<Control-Key-2>", lambda _event: self.show_page("timeline"))
        root.bind_all("<Control-Key-3>", lambda _event: self.show_page("bst"))
        root.bind_all("<Control-Key-4>", lambda _event: self.show_page("history"))

    def build_app_menu(self):
        menu_bar = tk.Menu(self.root)

        file_menu = tk.Menu(menu_bar, tearoff=False)
        file_menu.add_command(label="Ekspor timeline...", command=self.export_timeline)
        file_menu.add_separator()
        file_menu.add_command(label="Keluar", command=self.root.destroy)
        menu_bar.add_cascade(label="File", menu=file_menu)

        navigation_menu = tk.Menu(menu_bar, tearoff=False)
        for page_key, label in (
            ("graph", "Graf Relasi"),
            ("timeline", "Timeline"),
            ("bst", "Indeks Waktu"),
            ("history", "Jejak Analisis"),
        ):
            navigation_menu.add_command(
                label=label,
                command=lambda key=page_key: self.show_page(key),
            )
        menu_bar.add_cascade(label="Navigasi", menu=navigation_menu)

        help_menu = tk.Menu(menu_bar, tearoff=False)
        help_menu.add_command(
            label="Tentang",
            command=lambda: messagebox.showinfo(
                "Tentang Forensic Atlas",
                "Forensic Atlas adalah simulator timeline digital forensik "
                "dengan data fiktif untuk pembelajaran.",
                parent=self.root,
            ),
        )
        menu_bar.add_cascade(label="Bantuan", menu=help_menu)
        self.root.configure(menu=menu_bar)

    def draw_nav_icon(self, canvas, page_key):
        stroke = "#b9cad8"
        if page_key == "graph":
            canvas.create_line(4, 14, 10, 5, 16, 13, fill=stroke, width=1.5)
            for x, y in ((4, 14), (10, 5), (16, 13)):
                canvas.create_oval(x - 2, y - 2, x + 2, y + 2, outline=stroke, width=1.4)
        elif page_key == "timeline":
            canvas.create_line(3, 10, 17, 10, fill=stroke, width=1.4)
            for x in (4, 10, 16):
                canvas.create_oval(x - 2, 8, x + 2, 12, outline=stroke, width=1.3)
        elif page_key == "bst":
            canvas.create_line(10, 4, 5, 10, 15, 10, 3, 16, 7, 16, 13, 16, 17, 16,
                               fill=stroke, width=1.3)
            for x, y in ((10, 4), (5, 10), (15, 10), (3, 16), (7, 16), (13, 16), (17, 16)):
                canvas.create_oval(x - 1.4, y - 1.4, x + 1.4, y + 1.4, fill=self.NAVY, outline=stroke)
        else:
            for y in (5, 10, 15):
                canvas.create_oval(3, y - 1.2, 5.4, y + 1.2, outline=stroke, width=1.2)
                canvas.create_line(8, y, 17, y, fill=stroke, width=1.3)

    def draw_sparkline(self, canvas, color, values):
        width, height = 78, 30
        low, high = min(values), max(values)
        spread = max(1, high - low)
        points = []
        for index, value in enumerate(values):
            x = 3 + index * (width - 6) / (len(values) - 1)
            y = height - 4 - ((value - low) / spread) * (height - 9)
            points.extend((x, y))
        canvas.create_line(*points, fill=color, width=1.7, smooth=True)
        canvas.create_oval(points[-2] - 2, points[-1] - 2, points[-2] + 2,
                           points[-1] + 2, fill=color, outline=color)

    def draw_metric_icon(self, canvas, label, color):
        canvas.create_oval(1, 1, 33, 33, fill=self.SURFACE_SOFT, outline=self.BORDER)
        if label == "Aktivitas":
            canvas.create_line(8, 18, 13, 18, 16, 11, 20, 24, 24, 15, 27, 15,
                               fill=color, width=2, smooth=True)
        elif label == "Perangkat":
            canvas.create_rectangle(10, 7, 24, 27, outline=color, width=2)
            canvas.create_line(14, 23, 20, 23, fill=color, width=1.5)
        elif label == "File Artefak":
            canvas.create_polygon(10, 7, 20, 7, 25, 12, 25, 27, 10, 27,
                                  outline=color, fill="", width=2)
            canvas.create_line(19, 8, 19, 13, 24, 13, fill=color, width=1.5)
            canvas.create_line(13, 18, 22, 18, fill=color, width=1.5)
            canvas.create_line(13, 22, 22, 22, fill=color, width=1.5)
        else:
            for y in (10, 17, 24):
                canvas.create_line(10, y, 24, y, fill=color, width=2)
                canvas.create_oval(7, y - 1.5, 10, y + 1.5, fill=color, outline="")

    def widget_tree(self, widget):
        yield widget
        for child in widget.winfo_children():
            yield from self.widget_tree(child)

    def toggle_theme(self):
        if not self.dark_mode:
            self.light_widget_colors = {}
            for widget in self.widget_tree(self.root):
                saved = {}
                for option in ("bg", "fg", "highlightbackground", "insertbackground",
                               "selectbackground", "activebackground", "activeforeground"):
                    if option in widget.keys():
                        saved[option] = widget.cget(option)
                self.light_widget_colors[widget] = saved
            dark_map = {
                "#F7F7F5": "#0B1120", "#ffffff": "#111C2E", "#fbfbf9": "#17243A",
                "#273332": "#F1F5F9", "#717d7c": "#94A3B8", "#e6e6e2": "#26364F",
                "#253c39": "#111C2E", "#0f766e": "#14B8A6", "#2563eb": "#3B82F6",
                "#f0f1ee": "#17243A", "#667372": "#94A3B8", "#dce9ff": "#26364F",
                "#8fa9c1": "#94A3B8", "#2b4058": "#26364F", "#19334f": "#0B1120",
                "#a9bbce": "#94A3B8", "#6be0c3": "#10B981", "#24445f": "#17243A",
                "#315b78": "#26364F", "#24516b": "#17243A", "#bdcbd8": "#CBD5E1",
                "#8398ad": "#64748B", "#fff4d8": "#332A18", "#956500": "#F59E0B",
                "#745715": "#FCD34D", "#e4f5f1": "#0D3437", "#087e6b": "#14B8A6",
                "#e3eaf2": "#26364F", "#d2deea": "#26364F", "#173d52": "#17243A",
                "#d7e2ea": "#CBD5E1", "#e1ece9": "#26364F", "#42d7bd": "#14B8A6",
                "#fff0ed": "#3B1D26", "#b42318": "#EF4444", "#1b4f7a": "#3B82F6",
                "#0b625c": "#0F766E", "#e9eff6": "#17243A", "#426a63": "#94A3B8",
                "#7163a8": "#8B5CF6", "#a66b19": "#F59E0B", "#526d88": "#3B82F6",
                "#397a59": "#10B981", "#b7791f": "#F59E0B", "#64748b": "#64748B",
                "#10b981": "#10B981", "#14b8a6": "#14B8A6",
                "#3b82f6": "#3B82F6", "#f59e0b": "#F59E0B",
                "#ef4444": "#EF4444", "#8b5cf6": "#8B5CF6",
                "#cbd5df": "#26364F", "#d9e3ed": "#26364F", "#9aa9b8": "#64748B",
                "#aebbc8": "#64748B", "#91a2b4": "#94A3B8", "#dc2626": "#EF4444",
                "#e5e7eb": "#64748B", "#f7f8fa": "#111C2E", "#7163A8": "#8B5CF6",
                "#A66B19": "#F59E0B", "#526D88": "#3B82F6", "#397A59": "#10B981",
            }
            for widget, saved in self.light_widget_colors.items():
                updates = {}
                for option, value in saved.items():
                    color = str(value)
                    if color not in dark_map:
                        continue
                    if option in ("fg", "activeforeground") and color == "#ffffff":
                        continue
                    updates[option] = dark_map[color]
                if updates:
                    widget.configure(**updates)
            self.dark_mode = True
            self.APP_BG = "#0B1120"
            self.SURFACE = "#111C2E"
            self.SURFACE_SOFT = "#17243A"
            self.INK = "#F1F5F9"
            self.MUTED = "#94A3B8"
            self.BORDER = "#26364F"
            self.NAVY = "#111C2E"
            self.BLUE = "#3B82F6"
            self.TEAL = "#14B8A6"
            self.SUCCESS_BG = "#0D3437"
            self.WARNING_BG = "#332A18"
            self.WARNING_FG = "#FCD34D"
            self.DANGER_BG = "#3B1D26"
            self.DANGER_FG = "#EF4444"
        else:
            light_map = {
                "#0B1120": "#F7F7F5",
                "#111C2E": "#ffffff",
                "#17243A": "#fbfbf9",
                "#F1F5F9": "#273332",
                "#94A3B8": "#717d7c",
                "#26364F": "#e6e6e2",
                "#3B82F6": "#1b4f7a",
                "#14B8A6": "#0f766e",
                "#10B981": "#397a59",
                "#F59E0B": "#a66b19",
                "#EF4444": "#b42318",
                "#8B5CF6": "#7163a8",
                "#0D3437": "#e4f5f1",
                "#332A18": "#fff4d8",
                "#FCD34D": "#745715",
                "#CBD5E1": "#bdcbd8",
                "#64748B": "#8398ad",
                "#3B1D26": "#fff0ed",
                "#111214": "#F7F7F5",
                "#191b1f": "#ffffff",
                "#202329": "#fbfbf9",
                "#edf0f3": "#273332",
                "#a3acb7": "#717d7c",
                "#363a42": "#e6e6e2",
                "#071424": "#253c39",
                "#081426": "#F7F7F5",
                "#0d1e38": "#ffffff",
                "#112a48": "#fbfbf9",
                "#91b3d6": "#717d7c",
                "#1f4972": "#e6e6e2",
                "#4da3ff": "#0f766e",
                "#38a9ff": "#0f766e",
                "#102b4c": "#fff4d8",
                "#64b5ff": "#956500",
                "#a8c8e8": "#745715",
                "#1b4f7a": "#e4f5f1",
                "#172b29": "#e4f5f1",
                "#282b30": "#ffffff",
                "#26343b": "#dce9ff",
                "#26352f": "#e4f5f1",
                "#52bca8": "#0f766e",
                "#d7e2ea": "#273332",
            }
            for widget in self.widget_tree(self.root):
                updates = {}
                for option in ("bg", "fg", "highlightbackground", "highlightcolor",
                               "insertbackground", "selectbackground",
                               "activebackground", "activeforeground"):
                    if option in widget.keys():
                        try:
                            value = widget.cget(option)
                        except tk.TclError:
                            continue
                        if str(value) in light_map:
                            updates[option] = light_map[str(value)]
                if updates:
                    widget.configure(**updates)
            self.dark_mode = False
            self.APP_BG = "#F7F7F5"
            self.SURFACE = "#ffffff"
            self.SURFACE_SOFT = "#fbfbf9"
            self.INK = "#273332"
            self.MUTED = "#717d7c"
            self.BORDER = "#e6e6e2"
            self.NAVY = "#253c39"
            self.BLUE = "#2563eb"
            self.TEAL = "#0f766e"
            self.SUCCESS_BG = "#e4f5f1"
            self.WARNING_BG = "#fff4d8"
            self.WARNING_FG = "#745715"
            self.DANGER_BG = "#fff0ed"
            self.DANGER_FG = "#b42318"
        self.root.configure(bg=self.APP_BG)
        self.theme_button.configure(text="Use light theme" if self.dark_mode else "Use dark theme")
        self.style.configure("Treeview", background=self.SURFACE,
                             fieldbackground=self.SURFACE, foreground=self.INK)
        self.style.configure("Treeview.Heading", background=self.SURFACE_SOFT,
                             foreground=self.MUTED, padding=(10, 9))
        self.style.map("Treeview", background=[("selected", self.BLUE)],
                       foreground=[("selected", "#ffffff")])
        self.style.configure("TCombobox", fieldbackground=self.SURFACE,
                             background=self.SURFACE, foreground=self.INK,
                             arrowcolor=self.BLUE)
        self.style.configure("TCombobox", focuscolor=self.TEAL)
        self.style.configure("Vertical.TScrollbar", troughcolor=self.SURFACE_SOFT,
                             background=self.BORDER, bordercolor=self.SURFACE,
                             arrowcolor=self.MUTED)
        self.refresh_inspector()
        self.refresh_timeline()
        self.refresh_history()
        for preview, kind in getattr(self, "preview_canvases", []):
            self.draw_preview_thumbnail(preview, kind)
        self.draw_graph()
        self.show_page("graph" if self.current_page is self.graph_tab else
                       next(key for key, page in self.pages.items() if page is self.current_page))

    def open_command_palette(self):
        popup = tk.Toplevel(self.root)
        popup.title("Search and commands")
        popup.transient(self.root)
        popup.geometry("480x330")
        popup.configure(bg=self.SURFACE)
        popup.grab_set()
        tk.Label(popup, text="Search views and actions", bg=self.SURFACE,
                 fg=self.INK, font=("Segoe UI", 13, "bold")).pack(anchor="w", padx=18, pady=(16, 8))
        query_var = tk.StringVar()
        entry = tk.Entry(popup, textvariable=query_var, bg=self.SURFACE_SOFT,
                         fg=self.INK, insertbackground=self.BLUE, relief="flat",
                         highlightthickness=1, highlightbackground=self.BORDER,
                         highlightcolor=self.TEAL)
        entry.pack(fill="x", padx=18, ipady=8)
        commands = (
            ("Graph Relasi", lambda: self.show_page("graph")),
            ("Timeline", lambda: self.show_page("timeline")),
            ("Indeks Waktu", lambda: self.show_page("bst")),
            ("Jejak Analisis", lambda: self.show_page("history")),
            ("Tambah Relasi", self.open_relation_popover),
            ("Ganti Tema", self.toggle_theme),
        )
        listing = tk.Listbox(popup, bg=self.SURFACE, fg=self.INK,
                             selectbackground=self.BLUE, relief="flat",
                             highlightthickness=0, font=("Segoe UI", 10))
        listing.pack(fill="both", expand=True, padx=18, pady=10)

        def refresh(_event=None):
            term = query_var.get().lower()
            listing.delete(0, "end")
            for label, _action in commands:
                if term in label.lower():
                    listing.insert("end", label)

        def run_selected(_event=None):
            selected = listing.curselection()
            if not selected:
                return
            name = listing.get(selected[0])
            action = dict(commands)[name]
            popup.destroy()
            action()

        listing.bind("<Double-Button-1>", run_selected)
        listing.bind("<Return>", run_selected)
        entry.bind("<KeyRelease>", refresh)
        refresh()
        entry.focus_set()

    def open_component_sheet(self):
        popup = tk.Toplevel(self.root)
        popup.title("Design components and tokens")
        popup.transient(self.root)
        popup.geometry("720x640")
        popup.configure(bg=self.APP_BG)
        tk.Label(popup, text="Component sheet", bg=self.APP_BG, fg=self.INK,
                 font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=22, pady=(18, 3))
        tk.Label(popup, text="Core interaction states and design tokens",
                 bg=self.APP_BG, fg=self.MUTED, font=("Segoe UI", 9)).pack(
                     anchor="w", padx=22, pady=(0, 14))
        sample = tk.Frame(popup, bg=self.SURFACE, highlightbackground=self.BORDER,
                          highlightthickness=1)
        sample.pack(fill="x", padx=22, pady=(0, 14))
        tk.Button(sample, text="Primary action", bg=self.TEAL, fg="white",
                  relief="flat", padx=14, pady=7).pack(side="left", padx=14, pady=14)
        tk.Button(sample, text="Secondary", bg=self.SURFACE_SOFT, fg=self.INK,
                  relief="flat", padx=14, pady=7).pack(side="left", padx=5)
        segmented = tk.Frame(sample, bg=self.SURFACE_SOFT, padx=2, pady=2)
        segmented.pack(side="left", padx=10)
        tk.Label(segmented, text="BFS", bg=self.TEAL, fg="#ffffff",
                 padx=9, pady=5, font=("Segoe UI", 8, "bold")).pack(side="left")
        tk.Label(segmented, text="DFS", bg=self.SURFACE_SOFT, fg=self.MUTED,
                 padx=9, pady=5, font=("Segoe UI", 8, "bold")).pack(side="left")
        ttk.Combobox(sample, values=("D01", "E01", "F01"), state="readonly",
                     width=12).pack(side="left", padx=12)
        tk.Label(sample, text="SIMULATION", bg=self.WARNING_BG, fg=self.WARNING_FG,
                 padx=9, pady=5, font=("Segoe UI", 8, "bold")).pack(side="right", padx=14)
        focus_input = tk.Entry(
            popup,
            bg=self.SURFACE,
            fg=self.INK,
            insertbackground=self.TEAL,
            relief="flat",
            highlightthickness=2,
            highlightbackground=self.BORDER,
            highlightcolor=self.TEAL,
        )
        focus_input.insert(0, "Focused input state")
        focus_input.pack(fill="x", padx=22, pady=(0, 12), ipady=6)

        node_row = tk.Frame(popup, bg=self.APP_BG)
        node_row.pack(fill="x", padx=22)
        for name, color in (("Account", "#3B82F6"), ("Activity", "#14B8A6"),
                            ("Device", "#F59E0B"), ("File", "#10B981")):
            tk.Label(node_row, text=f"●  {name}", bg=self.SURFACE, fg=color,
                     padx=12, pady=8).pack(side="left", padx=(0, 8))

        skeleton = tk.Frame(popup, bg=self.SURFACE, highlightbackground=self.BORDER,
                            highlightthickness=1, padx=14, pady=10)
        skeleton.pack(fill="x", padx=22, pady=(12, 0))
        tk.Label(skeleton, text="GRAPH LOADING STATE", bg=self.SURFACE,
                 fg=self.MUTED, font=("Segoe UI", 7, "bold")).pack(anchor="w", pady=(0, 7))
        skeleton_canvas = tk.Canvas(skeleton, height=28, bg=self.SURFACE,
                                    highlightthickness=0)
        skeleton_canvas.pack(fill="x")
        skeleton_canvas.create_rectangle(8, 8, 190, 19, fill=self.SURFACE_SOFT, outline="")
        skeleton_canvas.create_rectangle(210, 8, 390, 19, fill=self.SURFACE_SOFT, outline="")
        skeleton_canvas.create_rectangle(415, 8, 600, 19, fill=self.SURFACE_SOFT, outline="")

        toast = tk.Frame(popup, bg=self.SUCCESS_BG, padx=12, pady=9)
        toast.pack(fill="x", padx=22, pady=12)
        tk.Label(toast, text="Saved", bg=self.SUCCESS_BG, fg=self.TEAL,
                 font=("Segoe UI", 9, "bold")).pack(side="left")
        tk.Label(toast, text="  Relation added to the simulation graph.",
                 bg=self.SUCCESS_BG, fg=self.MUTED, font=("Segoe UI", 9)).pack(side="left")

        tokens = tk.Frame(popup, bg=self.SURFACE, highlightbackground=self.BORDER,
                          highlightthickness=1, padx=14, pady=12)
        tokens.pack(fill="both", expand=True, padx=22, pady=(0, 20))
        tk.Label(tokens, text="DESIGN TOKENS", bg=self.SURFACE, fg=self.INK,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        token_text = (
            "Colors   Canvas #0B1120  ·  Panel #111C2E  ·  Card #17243A  ·  Blue #3B82F6  ·  Teal #14B8A6\n"
            "Spacing  4 / 8 / 12 / 16 / 24 / 32 px\n"
            "Type      11 / 13 / 16 / 20 / 28 px  ·  UI: Segoe UI  ·  IDs: Consolas\n"
            "Radius    8 px inputs  ·  12 px cards  ·  pill badges"
        )
        tk.Label(tokens, text=token_text, bg=self.SURFACE, fg=self.MUTED,
                 justify="left", font=("Consolas", 9), pady=8).pack(anchor="w")

    def show_page(self, page_key):
        page = self.pages[page_key]
        if self.current_page is not None:
            self.current_page.pack_forget()
        page.pack(fill="both", expand=True)
        self.current_page = page
        self.current_page_key = page_key
        names = {
            "graph": "Graf Relasi",
            "timeline": "Timeline",
            "bst": "Indeks Waktu",
            "history": "Jejak Analisis",
        }
        self.breadcrumb_label.configure(
            text=f"◆  DIGITAL FORENSIC TIMELINE SIMULATOR  [{names[page_key].upper()}]"
        )
        for key, tab in getattr(self, "top_tabs", {}).items():
            active = key == page_key
            tab.configure(
                bg=self.BLUE if active else self.SURFACE_SOFT,
                fg="#ffffff" if active else self.MUTED,
            )
        for key, (item, icon, label, shortcut) in self.nav_items.items():
            active = key == page_key
            background = (
                self.SUCCESS_BG if active else
                (self.SURFACE_SOFT if self.dark_mode else self.NAVY)
            )
            item.configure(
                bg=background,
            )
            icon.configure(bg=background)
            label.configure(
                bg=background,
                fg=self.TEAL if active else "#bdcbd8",
            )
            shortcut.configure(
                bg=background,
                fg=self.TEAL if active else "#8398ad",
            )

    def hover_nav(self, page_key, hovered):
        if self.current_page_key == page_key:
            return
        item, icon, label, shortcut = self.nav_items[page_key]
        background = self.SURFACE_SOFT if hovered else self.NAVY
        foreground = self.INK if hovered else "#bdcbd8"
        item.configure(bg=background)
        icon.configure(bg=background)
        label.configure(bg=background, fg=foreground)
        shortcut.configure(bg=background, fg=self.MUTED if hovered else "#8398ad")

    def update_metrics(self):
        for _label, (value_label, getter) in self.metric_labels.items():
            value_label.configure(text=str(getter()))

    def build_timeline_tab(self):
        self.timeline_search = tk.StringVar()
        self.timeline_start = tk.StringVar()
        self.timeline_end = tk.StringVar()
        self.timeline_count = tk.StringVar(value="0 EVENTS")
        self.timeline_current_id = None

        left = tk.Frame(self.timeline_tab, bg=self.SURFACE, width=330)
        left.pack(side="left", fill="y", padx=(14, 8), pady=14)
        left.pack_propagate(False)

        tk.Label(left, text="1. Tambah Aktivitas Simulasi", fg=self.INK,
                 bg=self.SURFACE, font=("Segoe UI", 11, "bold")).pack(
                     anchor="w", padx=12, pady=(12, 10))

        fields = (
            ("ID Aktivitas (contoh: E17)", "activity"),
            ("Timestamp (YYYY-MM-DD HH:MM)", "timestamp"),
            ("Jenis Aksi (Akses/Ubah/Salin/Hapus)", "action"),
        )
        self.timeline_activity_var = tk.StringVar(value=project_next_activity_id(self.project))
        self.timeline_timestamp_var = tk.StringVar(value="2026-11-21 16:00")
        self.timeline_action_var = tk.StringVar(value="Akses")
        for label, key in fields:
            tk.Label(left, text=label, fg=self.MUTED, bg=self.SURFACE,
                     font=("Segoe UI", 8)).pack(anchor="w", padx=12, pady=(6, 2))
            var = getattr(self, f"timeline_{key}_var")
            tk.Entry(left, textvariable=var, bg=self.SURFACE_SOFT, fg=self.INK,
                     relief="flat", highlightthickness=1,
                     highlightbackground=self.BORDER, highlightcolor=self.TEAL).pack(
                         fill="x", padx=12, ipady=5)

        tk.Label(left, text="Perangkat (Device ID)", fg=self.MUTED,
                 bg=self.SURFACE, font=("Segoe UI", 8)).pack(anchor="w", padx=12, pady=(8, 2))
        self.timeline_device_var = tk.StringVar(value="D01")
        ttk.Combobox(left, textvariable=self.timeline_device_var,
                     values=("D01", "D02", "D03"), state="readonly").pack(
                         fill="x", padx=12)

        tk.Label(left, text="File Artefak (File ID)", fg=self.MUTED,
                 bg=self.SURFACE, font=("Segoe UI", 8)).pack(anchor="w", padx=12, pady=(8, 2))
        self.timeline_file_var = tk.StringVar(value="F01")
        ttk.Combobox(left, textvariable=self.timeline_file_var,
                     values=("F01", "F02", "F03", "F04", "F05"), state="readonly").pack(
                         fill="x", padx=12)

        tk.Label(left, text="Akun Simulasi (contoh: ACC01)", fg=self.MUTED,
                 bg=self.SURFACE, font=("Segoe UI", 8)).pack(anchor="w", padx=12, pady=(8, 2))
        self.timeline_account_var = tk.StringVar(value="ACC01")
        ttk.Combobox(left, textvariable=self.timeline_account_var,
                     values=("ACC01", "ACC02"), state="readonly").pack(
                         fill="x", padx=12)

        tk.Label(left, text="Keterangan Aktivitas", fg=self.MUTED,
                 bg=self.SURFACE, font=("Segoe UI", 8)).pack(anchor="w", padx=12, pady=(8, 2))
        self.timeline_description_var = tk.StringVar()
        tk.Entry(left, textvariable=self.timeline_description_var, bg=self.SURFACE_SOFT,
                 fg=self.INK, relief="flat", highlightthickness=1,
                 highlightbackground=self.BORDER, highlightcolor=self.TEAL).pack(
                     fill="x", padx=12, ipady=5)

        tk.Button(left, text="Simpan ke Kronologi & Graph",
                  command=self.add_timeline_activity,
                  bg=self.TEAL, fg="#ffffff", activebackground="#0b625c",
                  relief="flat", font=("Segoe UI", 9, "bold"), pady=7,
                  cursor="hand2").pack(fill="x", padx=12, pady=(14, 10))

        meta = tk.Frame(left, bg=self.SURFACE)
        meta.pack(fill="x", padx=12, pady=(2, 8))
        tk.Button(meta, text="+ Registrasi Berkas", command=self.open_add_activity,
                  bg=self.TEAL, fg="#ffffff", relief="flat",
                  font=("Segoe UI", 8, "bold"), pady=5).pack(side="left", fill="x", expand=True)
        tk.Button(meta, text="+ Perangkat", command=self.open_add_activity,
                  bg=self.NAVY, fg="#ffffff", relief="flat",
                  font=("Segoe UI", 8, "bold"), pady=5).pack(side="left", fill="x", expand=True, padx=(6, 0))
        tk.Button(meta, text="+ File Artefak", command=self.open_add_activity,
                  bg="#7a6da8", fg="#ffffff", relief="flat",
                  font=("Segoe UI", 8, "bold"), pady=5).pack(side="left", fill="x", expand=True, padx=(6, 0))

        right = tk.Frame(self.timeline_tab, bg=self.SURFACE)
        right.pack(side="left", fill="both", expand=True, padx=(8, 14), pady=14)

        nav_card = tk.Frame(right, bg=self.SURFACE_SOFT,
                            highlightbackground=self.BORDER, highlightthickness=1)
        nav_card.pack(fill="x")
        tk.Label(nav_card, text="Navigasi Node Doubly Linked List (Prev ⇄ Current ⇄ Next)",
                 fg="#F59E0B", bg=self.SURFACE_SOFT, font=("Segoe UI", 9, "bold")).pack(
                     anchor="w", padx=12, pady=(10, 8))
        nav_buttons = tk.Frame(nav_card, bg=self.SURFACE_SOFT)
        nav_buttons.pack(fill="x", padx=12, pady=(0, 10))
        tk.Button(nav_buttons, text="◀ Previous", command=lambda: self.navigate_timeline(-1),
                  bg=self.SURFACE, fg=self.INK, relief="flat",
                  font=("Segoe UI", 8, "bold"), padx=10, pady=5).pack(side="left")
        tk.Button(nav_buttons, text="Next ▶", command=lambda: self.navigate_timeline(1),
                  bg=self.SURFACE, fg=self.INK, relief="flat",
                  font=("Segoe UI", 8, "bold"), padx=10, pady=5).pack(side="right")

        nodes = tk.Frame(nav_card, bg=self.SURFACE_SOFT)
        nodes.pack(fill="x", padx=12, pady=(0, 12))
        self.timeline_prev_label = tk.Label(nodes, text="PREV\nNone (Head)", bg=self.SURFACE,
                                            fg=self.MUTED, justify="left", anchor="nw",
                                            padx=10, pady=8)
        self.timeline_prev_label.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.timeline_current_label = tk.Label(nodes, text="CURRENT NODE (ACTIVE)",
                                               bg=self.WARNING_BG, fg=self.INK, justify="left",
                                               anchor="nw", padx=10, pady=8)
        self.timeline_current_label.pack(side="left", fill="x", expand=True, padx=6)
        self.timeline_next_label = tk.Label(nodes, text="NEXT\nNone (Tail)", bg=self.SURFACE,
                                            fg=self.MUTED, justify="left", anchor="nw",
                                            padx=10, pady=8)
        self.timeline_next_label.pack(side="left", fill="x", expand=True, padx=(6, 0))

        table_card = tk.Frame(right, bg=self.SURFACE,
                              highlightbackground=self.BORDER, highlightthickness=1)
        table_card.pack(fill="both", expand=True, pady=(10, 0))
        table_title = tk.Frame(table_card, bg=self.SURFACE)
        table_title.pack(fill="x", padx=10, pady=(8, 6))
        tk.Label(table_title, text="Kronologi Aktivitas Terurut (Array List & DLL)",
                 fg=self.INK, bg=self.SURFACE, font=("Segoe UI", 9, "bold")).pack(side="left")
        tk.Button(table_title, text="Ekspor Ringkasan Temuan (.csv)",
                  command=self.export_timeline, bg=self.TEAL, fg="#ffffff",
                  relief="flat", font=("Segoe UI", 8, "bold"), padx=8, pady=4).pack(side="right")
        tk.Label(table_title, textvariable=self.timeline_count,
                 fg=self.MUTED, bg=self.SURFACE, font=("Segoe UI", 8)).pack(side="right", padx=8)

        frame = tk.Frame(table_card, bg=self.SURFACE)
        frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        columns = ("id", "timestamp", "device", "action", "file", "account", "description")
        tree = ttk.Treeview(frame, columns=columns, show="headings")
        headings = (
            ("id", "ID", 58), ("timestamp", "TIMESTAMP", 135),
            ("device", "PERANGKAT", 82), ("action", "AKSI", 72),
            ("file", "FILE", 70), ("account", "AKUN", 65),
            ("description", "KETERANGAN SIMULASI", 220),
        )
        for key, label, width in headings:
            tree.heading(key, text=label)
            tree.column(key, width=width, anchor="w", stretch=True)
        tree.pack(side="left", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        scrollbar.pack(side="right", fill="y")
        tree.configure(yscrollcommand=scrollbar.set)
        tree.bind("<<TreeviewSelect>>", self.on_timeline_select)
        self.timeline_tree = tree
        self.refresh_timeline()

    def get_filtered_timeline(self):
        query = self.timeline_search.get().strip().lower()
        start = self.timeline_start.get().strip()
        end = self.timeline_end.get().strip()
        if start and not is_valid_timestamp(start):
            start = ""
        if end and not is_valid_timestamp(end):
            end = ""
        if start and end and start > end:
            start, end = "", ""

        rows = []
        for timestamp, activity in project_chronology(self.project):
            searchable = " ".join(str(value).lower() for value in (
                timestamp,
                activity["activity_id"],
                activity["action"],
                activity["device_id"],
                activity.get("account_id", ""),
                activity["description"],
            ))
            if query and query not in searchable:
                continue
            if start and timestamp < start:
                continue
            if end and timestamp > end:
                continue
            rows.append((timestamp, activity))
        return rows

    def reset_timeline_filters(self):
        self.timeline_search.set("")
        self.timeline_start.set("")
        self.timeline_end.set("")
        self.refresh_timeline()

    def open_add_activity(self):
        popup = tk.Toplevel(self.root)
        popup.title("Tambah aktivitas simulasi")
        popup.transient(self.root)
        popup.geometry("560x680")
        popup.resizable(False, False)
        popup.configure(bg=self.SURFACE)
        popup.grab_set()

        tk.Label(popup, text="Tambah aktivitas", fg=self.INK, bg=self.SURFACE,
                 font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=18, pady=(16, 12))
        tk.Label(
            popup,
            text="Isi semua pilihan utama, lalu pilih file yang terlibat bila ada.",
            fg=self.MUTED,
            bg=self.SURFACE,
            font=("Segoe UI", 9),
        ).pack(anchor="w", padx=18, pady=(0, 10))

        timestamp_var = tk.StringVar()
        device_var = tk.StringVar()
        action_var = tk.StringVar(value="Akses / dibuka")
        description_var = tk.StringVar()
        account_var = tk.StringVar()
        devices = self.project["registry"]["devices"]
        files = self.project["registry"]["files"]
        accounts = self.project.get("accounts", {})
        action_labels = {
            "access": "Akses",
            "create": "Dibuat",
            "delete": "Dihapus",
            "modify": "Diubah",
            "open": "Dibuka",
            "transfer": "Dipindahkan / disalin",
        }
        next_id = project_next_activity_id(self.project)
        timestamp_var.set("2026-12-05 12:30")

        tk.Label(popup, text=f"ACTIVITY ID  ·  {next_id}", fg=self.TEAL,
                 bg=self.SURFACE, font=("Consolas", 8, "bold")).pack(
                     anchor="w", padx=18, pady=(0, 8))

        tk.Label(popup, text="Tanggal dan waktu", fg=self.MUTED,
                 bg=self.SURFACE, font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=18)
        tk.Entry(popup, textvariable=timestamp_var, bg=self.SURFACE_SOFT,
                 fg=self.INK, relief="flat", highlightthickness=1,
                 highlightbackground=self.BORDER, highlightcolor=self.TEAL).pack(
                     fill="x", padx=18, pady=(3, 10), ipady=5)
        tk.Label(popup, text="Format: YYYY-MM-DD HH:MM  Contoh: 2026-12-05 12:30",
                 fg=self.MUTED, bg=self.SURFACE, font=("Segoe UI", 8)).pack(
                     anchor="w", padx=18, pady=(0, 6))

        account_labels = {
            f"{account_id} · {item['name']}": account_id
            for account_id, item in accounts.items()
        }
        if account_labels:
            tk.Label(popup, text="Akun yang melakukan aktivitas", fg=self.MUTED,
                     bg=self.SURFACE, font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=18)
            ttk.Combobox(popup, textvariable=account_var, values=list(account_labels),
                         state="readonly").pack(fill="x", padx=18, pady=(3, 10))
            account_var.set(next(iter(account_labels)))

        device_labels = {
            f"{device_id} · {item['name']}": device_id
            for device_id, item in devices.items()
        }
        tk.Label(popup, text="Perangkat yang digunakan", fg=self.MUTED,
                 bg=self.SURFACE, font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=18)
        ttk.Combobox(popup, textvariable=device_var, values=list(device_labels),
                     state="readonly").pack(fill="x", padx=18, pady=(3, 10))
        if device_labels:
            device_var.set(next(iter(device_labels)))

        action_label_to_id = {label: action for action, label in action_labels.items()}
        tk.Label(popup, text="Apa yang terjadi?", fg=self.MUTED,
                 bg=self.SURFACE, font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=18)
        ttk.Combobox(popup, textvariable=action_var, values=list(action_label_to_id),
                     state="readonly").pack(fill="x", padx=18, pady=(3, 10))

        tk.Label(popup, text="File atau bukti yang terlibat (boleh lebih dari satu)", fg=self.MUTED,
                 bg=self.SURFACE, font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=18)
        file_checks = tk.Frame(popup, bg=self.SURFACE_SOFT, highlightthickness=1,
                               highlightbackground=self.BORDER)
        file_checks.pack(fill="x", padx=18, pady=(3, 10))
        file_vars = {}
        for file_id, item in files.items():
            var = tk.BooleanVar(value=False)
            file_vars[file_id] = var
            tk.Checkbutton(
                file_checks,
                text=f"{file_id} · {item['name']}",
                variable=var,
                bg=self.SURFACE_SOFT,
                fg=self.INK,
                selectcolor=self.SURFACE,
                activebackground=self.SURFACE_SOFT,
                activeforeground=self.INK,
                anchor="w",
            ).pack(fill="x", padx=10, pady=3)

        tk.Label(popup, text="Catatan singkat", fg=self.MUTED,
                 bg=self.SURFACE, font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=18)
        tk.Entry(popup, textvariable=description_var, bg=self.SURFACE_SOFT,
                 fg=self.INK, relief="flat", highlightthickness=1,
                 highlightbackground=self.BORDER, highlightcolor=self.TEAL).pack(
                     fill="x", padx=18, pady=(3, 10), ipady=5)
        message = tk.Label(popup, text="", fg=self.DANGER_FG, bg=self.SURFACE,
                           font=("Segoe UI", 8))
        message.pack(anchor="w", padx=18)

        def save_activity():
            timestamp = timestamp_var.get().strip()
            if not is_valid_timestamp(timestamp):
                message.configure(text="Timestamp harus berformat YYYY-MM-DD HH:MM.")
                return
            device_label = device_var.get().strip()
            if not device_label or device_label not in device_labels:
                message.configure(text="Pilih perangkat untuk aktivitas.")
                return
            action_label = action_var.get().strip()
            if action_label not in action_label_to_id:
                message.configure(text="Pilih aksi yang valid.")
                return
            account_label = account_var.get().strip()
            if account_label and account_label not in account_labels:
                message.configure(text="Pilih akun yang valid.")
                return
            selected_files = [
                file_id for file_id, var in file_vars.items() if var.get()
            ]
            try:
                activity = make_activity(
                    project_next_activity_id(self.project),
                    timestamp,
                    device_labels[device_label],
                    action_label_to_id[action_label],
                    selected_files,
                    description_var.get().strip(),
                )
                if account_label:
                    activity["account_id"] = account_labels[account_label]
                project_add_activity(self.project, activity)
                stack_push(self.project["analysis_stack"], f"Aktivitas {activity['activity_id']} ditambahkan")
            except (ValueError, KeyError, TypeError) as error:
                message.configure(text=str(error))
                return
            popup.destroy()
            messagebox.showinfo(
                "Aktivitas berhasil ditambahkan",
                f"Aktivitas {activity['activity_id']} sudah disimpan dan ditampilkan pada timeline.",
                parent=self.root,
            )
            self.timeline_search.set("")
            self.timeline_start.set("")
            self.timeline_end.set("")
            if hasattr(self, "start_combo"):
                vertices = self.graph_vertices()
                self.start_combo.configure(values=vertices)
                self.target_combo.configure(values=[""] + vertices)
            self.update_metrics()
            self.refresh_history()
            self.refresh_timeline()
            self.refresh_bst_tree()
            self.refresh_inspector()
            self.draw_graph(highlighted=set(self.active_path or []))

        tk.Button(popup, text="Simpan aktivitas", command=save_activity,
                  bg=self.TEAL, fg="#ffffff", activebackground="#0b625c",
                  relief="flat", font=("Segoe UI", 9, "bold"), pady=8,
                  cursor="hand2").pack(fill="x", padx=18, pady=(4, 14))
        popup.bind("<Return>", lambda _event: save_activity())
        popup.bind("<Escape>", lambda _event: popup.destroy())

    def export_timeline(self):
        rows = self.get_filtered_timeline()
        if not rows:
            messagebox.showwarning(
                "Tidak ada data",
                "Tidak ada aktivitas yang cocok untuk diekspor.",
                parent=self.root,
            )
            return

        path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Ekspor timeline aktivitas",
            defaultextension=".csv",
            filetypes=(("CSV files", "*.csv"), ("All files", "*.*")),
            initialfile="timeline-aktivitas.csv",
        )
        if not path:
            return

        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as export_file:
                writer = csv.writer(export_file)
                writer.writerow((
                    "Timestamp",
                    "Activity ID",
                    "Device ID",
                    "Action",
                    "Account ID",
                    "File IDs",
                    "Description",
                ))
                for timestamp, activity in rows:
                    writer.writerow((
                        timestamp,
                        activity["activity_id"],
                        activity["device_id"],
                        activity["action"],
                        activity.get("account_id", ""),
                        ", ".join(activity["file_ids"]),
                        activity["description"],
                    ))
        except (OSError, csv.Error) as error:
            messagebox.showerror(
                "Ekspor gagal",
                f"Data tidak dapat disimpan:\n{error}",
                parent=self.root,
            )
            return

        messagebox.showinfo(
            "Ekspor berhasil",
            f"{len(rows)} aktivitas disimpan ke:\n{path}",
            parent=self.root,
        )

    def refresh_timeline(self):
        rows = self.get_filtered_timeline()
        tree = getattr(self, "timeline_tree", None)
        if tree is None:
            return
        for item in tree.get_children(""):
            tree.delete(item)

        for index, (timestamp, activity) in enumerate(rows):
            tree.insert(
                "", "end",
                iid=activity["activity_id"],
                values=(
                    activity["activity_id"],
                    timestamp,
                    activity["device_id"],
                    activity["action"].capitalize(),
                    ", ".join(activity["file_ids"]) or "-",
                    activity.get("account_id", "-"),
                    activity["description"] or "-",
                ),
                tags=("even" if index % 2 == 0 else "odd", activity["action"]),
            )
        tree.tag_configure("odd", background=self.SURFACE_SOFT)
        tree.tag_configure("even", background=self.SURFACE)
        for action, color in self.ACTION_COLORS.items():
            tree.tag_configure(action, foreground=color)
        self.timeline_count.set(f"{len(rows)} EVENTS")

        if rows:
            if self.timeline_current_id not in {activity["activity_id"] for _timestamp, activity in rows}:
                self.timeline_current_id = rows[0][1]["activity_id"]
            self.update_timeline_navigation()

    def update_timeline_navigation(self):
        if not getattr(self, "timeline_current_id", None):
            rows = project_chronology(self.project)
            if rows:
                self.timeline_current_id = rows[0][1]["activity_id"]
        result = project_navigate(self.project, self.timeline_current_id)
        if result is None:
            self.timeline_prev_label.configure(text="PREV\nNone (Head)", fg=self.MUTED)
            self.timeline_current_label.configure(text="CURRENT NODE (ACTIVE)\nTidak ditemukan",
                                                   fg=self.INK)
            self.timeline_next_label.configure(text="NEXT\nNone (Tail)", fg=self.MUTED)
            return
        prev_activity, next_activity = result
        current = project_activity_by_id(self.project, self.timeline_current_id)

        def format_node(activity):
            if not activity:
                return "None (Head)"
            return f"[{activity['activity_id']}] {activity['timestamp']}\nD{activity['device_id'][1:]}  |  {activity['account_id'] if activity.get('account_id') else '-'}  |  {activity['action'].capitalize()}\n{activity['description'] or '-'}"

        self.timeline_prev_label.configure(
            text=f"PREVIOUS NODE\n{format_node(prev_activity)}",
            fg=self.MUTED,
        )
        if current:
            self.timeline_current_label.configure(
                text=f"CURRENT NODE (ACTIVE)\n[{current['activity_id']}] {current['timestamp']}\n"
                     f"{current['device_id']}  |  {current.get('account_id', '-')}  |  {current['action'].capitalize()}\n"
                     f"{current['description'] or '-'}",
                fg=self.INK,
            )
        self.timeline_next_label.configure(
            text=f"NEXT NODE\n{format_node(next_activity)}",
            fg=self.MUTED,
        )

    def on_timeline_select(self, _event=None):
        tree = self.timeline_tree
        selected = tree.selection()
        if selected:
            self.timeline_current_id = selected[0]
            self.update_timeline_navigation()

    def navigate_timeline(self, direction):
        if not getattr(self, "timeline_current_id", None):
            return
        target = project_navigate_step(
            self.project, self.timeline_current_id, direction
        )
        if target:
            self.timeline_current_id = target["activity_id"]
            self.timeline_tree.selection_set(target["activity_id"])
            self.timeline_tree.see(target["activity_id"])
            self.update_timeline_navigation()

    def add_timeline_activity(self):
        activity_id = self.timeline_activity_var.get().strip() or project_next_activity_id(self.project)
        timestamp = self.timeline_timestamp_var.get().strip()
        action_text = self.timeline_action_var.get().strip().lower()
        action_map = {
            "akses": "access",
            "dibuka": "open",
            "buat": "create",
            "dibuat": "create",
            "ubah": "modify",
            "diubah": "modify",
            "salin": "transfer",
            "dipindahkan": "transfer",
            "hapus": "delete",
            "dihapus": "delete",
        }
        action = action_map.get(action_text)
        if not is_valid_timestamp(timestamp):
            messagebox.showerror("Timestamp tidak valid",
                                 "Gunakan format YYYY-MM-DD HH:MM.",
                                 parent=self.root)
            return
        if not action:
            messagebox.showerror("Aksi tidak valid",
                                 "Pilihan: Akses, Dibuat, Dibuka, Diubah, Dipindahkan, Dihapus.",
                                 parent=self.root)
            return
        activity = make_activity(
            activity_id,
            timestamp,
            self.timeline_device_var.get(),
            action,
            [self.timeline_file_var.get()],
            self.timeline_description_var.get().strip(),
        )
        activity["account_id"] = self.timeline_account_var.get()
        try:
            project_add_activity(self.project, activity)
            stack_push(self.project["analysis_stack"], f"Tambah aktivitas {activity_id}")
        except (ValueError, KeyError, TypeError) as error:
            messagebox.showerror("Gagal menyimpan", str(error), parent=self.root)
            return
        self.timeline_current_id = activity_id
        self.update_metrics()
        self.refresh_history()
        self.refresh_bst_tree()
        self.refresh_inspector()
        self.draw_graph(highlighted=set(self.active_path or []))
        self.refresh_timeline()
        self.timeline_activity_var.set(project_next_activity_id(self.project))

    def graph_vertices(self):
        return list(self.project["graph"]["adj"])

    def build_graph_tab(self):
        title = tk.Frame(self.graph_tab, bg=self.SURFACE)
        title.pack(fill="x", padx=18, pady=(12, 7))
        tk.Label(title, text="Relasi artefak", fg=self.INK, bg=self.SURFACE,
                 font=("Segoe UI", 17, "bold")).pack(side="left")
        for text, color in (
            ("Akun", "#3B82F6"), ("Aktivitas", "#14B8A6"),
            ("Perangkat", "#F59E0B"), ("File", "#10B981"),
        ):
            tk.Label(title, text=f"● {text}", fg=color, bg=self.SURFACE,
                     font=("Segoe UI", 8)).pack(side="right", padx=(12, 0))

        toolbar = tk.Frame(self.graph_tab, bg=self.SURFACE_SOFT,
                           highlightbackground=self.BORDER, highlightthickness=1)
        toolbar.pack(fill="x", padx=18, pady=(0, 10))
        vertices = self.graph_vertices()
        self.start_var = tk.StringVar(value="D01")
        self.target_var = tk.StringVar(value="F01")
        tk.Label(toolbar, text="Dari", bg=self.SURFACE_SOFT, fg=self.MUTED,
                 font=("Segoe UI", 8)).pack(side="left", padx=(12, 5))
        self.start_combo = ttk.Combobox(toolbar, textvariable=self.start_var,
                                        values=vertices, width=10)
        self.start_combo.pack(side="left", pady=7)
        tk.Label(toolbar, text="Ke", bg=self.SURFACE_SOFT, fg=self.MUTED,
                 font=("Segoe UI", 8)).pack(side="left", padx=(8, 5))
        self.target_combo = ttk.Combobox(toolbar, textvariable=self.target_var,
                                         values=[""] + vertices, width=10)
        self.target_combo.pack(side="left", pady=7)
        mode_control = tk.Frame(toolbar, bg=self.SURFACE_SOFT, padx=2, pady=2)
        mode_control.pack(side="left", padx=12)
        self.bfs_button = tk.Button(
            mode_control, text="BFS", command=lambda: self.traverse_graph("bfs"),
            bg=self.TEAL, fg="#ffffff", activebackground=self.TEAL,
            relief="flat", padx=10, pady=4, font=("Segoe UI", 8, "bold"),
            cursor="hand2",
        )
        self.bfs_button.pack(side="left")
        self.dfs_button = tk.Button(
            mode_control, text="DFS", command=lambda: self.traverse_graph("dfs"),
            bg=self.SURFACE_SOFT, fg=self.MUTED, activebackground=self.SURFACE_SOFT,
            relief="flat", padx=10, pady=4, font=("Segoe UI", 8, "bold"),
            cursor="hand2",
        )
        self.dfs_button.pack(side="left")
        tk.Button(toolbar, text="Reset", command=self.reset_graph,
                  bg=self.SURFACE, fg=self.INK, relief="flat",
                  font=("Segoe UI", 8), padx=10, pady=6,
                  cursor="hand2").pack(side="left")
        tk.Button(toolbar, text="+ Relasi", command=self.open_relation_popover,
                  bg=self.TEAL, fg="#ffffff", activebackground="#0b625c",
                  relief="flat", font=("Segoe UI", 8, "bold"),
                  padx=11, pady=6, cursor="hand2").pack(side="right", padx=8)
        self.route_label = tk.Label(
            toolbar,
            text="Jalur terpendek: D01 → E01 → F01 · 2 lompatan",
            bg=self.SUCCESS_BG,
            fg=self.TEAL,
            font=("Consolas", 8, "bold"),
            padx=10,
            pady=7,
        )
        self.route_label.pack(side="right", padx=6)

        body = tk.Frame(self.graph_tab, bg=self.SURFACE)
        body.pack(fill="both", expand=True, padx=18, pady=(0, 12))
        self.graph_area = tk.Frame(body, bg=self.SURFACE,
                                   highlightbackground=self.BORDER, highlightthickness=1)
        self.graph_area.pack(side="left", fill="both", expand=True)
        self.graph_controls = tk.Frame(body, width=320, bg=self.SURFACE,
                                       highlightbackground=self.BORDER, highlightthickness=1)
        self.graph_controls.pack(side="right", fill="y", padx=(12, 0))
        self.graph_controls.pack_propagate(False)

        self.zoom_level = 1.0
        zoom_tools = tk.Frame(self.graph_area, bg=self.SURFACE)
        zoom_tools.place(relx=0.98, rely=0.02, anchor="ne")
        for text, callback in (("−", lambda: self.zoom_graph(0.8)),
                               ("+", lambda: self.zoom_graph(1.25)),
                               ("Fit", self.reset_graph)):
            tk.Button(zoom_tools, text=text, command=callback,
                      bg=self.SURFACE, fg=self.INK, relief="flat",
                      font=("Segoe UI", 9, "bold"), padx=8, pady=4,
                      cursor="hand2").pack(side="left", padx=2)
        self.minimap = tk.Canvas(self.graph_area, width=132, height=82,
                                 bg=self.SURFACE, highlightthickness=1,
                                 highlightbackground=self.BORDER)
        self.minimap.place(relx=0.98, rely=0.98, anchor="se")
        self.refresh_inspector()
        self.build_view_previews()

    def build_view_previews(self):
        previews = tk.Frame(self.graph_tab, bg=self.SURFACE)
        previews.pack(fill="x", padx=18, pady=(0, 10))
        items = (
            ("timeline", "Timeline", "16 activity events", "swimlane"),
            ("bst", "Time Index", "Sorted timestamp records", "index"),
            ("history", "Analysis Trail", "3 investigation steps", "trail"),
        )
        self.preview_canvases = []
        for key, title, detail, style in items:
            card = tk.Frame(previews, bg=self.SURFACE,
                            highlightbackground=self.BORDER, highlightthickness=1,
                            cursor="hand2")
            card.pack(side="left", fill="x", expand=True, padx=(0, 9))
            preview = tk.Canvas(card, width=94, height=58, bg=self.SURFACE_SOFT,
                                highlightthickness=0)
            preview.pack(side="left", padx=10, pady=8)
            self.draw_preview_thumbnail(preview, style)
            text = tk.Frame(card, bg=self.SURFACE)
            text.pack(side="left", fill="both", expand=True, pady=10)
            tk.Label(text, text=title, fg=self.INK, bg=self.SURFACE,
                     font=("Segoe UI", 9, "bold")).pack(anchor="w")
            tk.Label(text, text=detail, fg=self.MUTED, bg=self.SURFACE,
                     font=("Segoe UI", 7)).pack(anchor="w", pady=(3, 0))
            for widget in (card, preview, text, *text.winfo_children()):
                widget.bind("<Button-1>", lambda _event, page=key: self.show_page(page))
            self.preview_canvases.append((preview, style))

    def draw_preview_thumbnail(self, canvas, style):
        canvas.delete("all")
        muted_line = self.BORDER if self.dark_mode else "#cbd5df"
        if style == "swimlane":
            for y in (16, 29, 42):
                canvas.create_line(5, y, 89, y, fill=muted_line)
            for x, y, color in (
                (18, 16, self.ACTION_COLORS["access"]),
                (38, 29, self.ACTION_COLORS["modify"]),
                (57, 16, self.ACTION_COLORS["create"]),
                (74, 42, self.BLUE),
            ):
                canvas.create_oval(x - 3, y - 3, x + 3, y + 3,
                                   fill=color, outline="")
        elif style == "index":
            for i, y in enumerate((13, 25, 37, 49)):
                canvas.create_line(8, y, 86, y, fill=muted_line)
                canvas.create_text(15, y - 4, text=f"0{i+1}", fill=self.MUTED,
                                  font=("Consolas", 6), anchor="w")
                canvas.create_line(33, y, 78 - i * 5, y, fill=self.TEAL, width=2)
        else:
            canvas.create_line(18, 8, 18, 51, fill=muted_line, width=2)
            for i, y in enumerate((12, 29, 46)):
                canvas.create_oval(14, y - 4, 22, y + 4,
                                   fill=self.TEAL if i == 0 else self.MUTED, outline="")
                canvas.create_line(30, y, 81, y, fill=muted_line, width=2)

    def graph_layout(self):
        adjacency = self.project["graph"]["adj"]
        groups = (
            ("ACC", 0.08, "#3B82F6"),
            ("E", 0.35, "#14B8A6"),
            ("D", 0.64, "#F59E0B"),
            ("F", 0.92, "#10B981"),
        )
        positions = {}
        colors = {}
        for prefix, x, color in groups:
            ids = sorted(
                (node for node in adjacency if node.startswith(prefix)),
                key=lambda node: (len(node), node),
            )
            for index, node in enumerate(ids):
                if prefix == "ACC":
                    y = 0.70 - (0.40 * index / max(1, len(ids) - 1))
                elif prefix == "D":
                    y = 0.78 - (0.56 * index / max(1, len(ids) - 1))
                elif prefix == "F":
                    y = 0.78 - (0.66 * index / max(1, len(ids) - 1))
                elif prefix == "E":
                    row = index // 2
                    y = 0.86 - (0.72 * row / max(1, (len(ids) + 1) // 2 - 1))
                    x = 0.31 if index % 2 == 0 else 0.39
                else:
                    y = 0.86 - (0.72 * index / max(1, len(ids) - 1))
                positions[node] = (x, y)
                colors[node] = color
        for node in adjacency:
            if node not in positions:
                positions[node] = (0.5, 0.5)
                colors[node] = "#91a2b4"
        return positions, colors

    def draw_graph(self, highlighted=None):
        if not hasattr(self, "graph_area"):
            return
        if self.animation_job:
            self.root.after_cancel(self.animation_job)
            self.animation_job = None
        self.path_dot = None
        if self.graph_canvas is not None:
            widget = self.graph_canvas.get_tk_widget()
            if widget.winfo_exists():
                widget.destroy()
        self.node_positions, node_colors = self.graph_layout()
        figure = Figure(figsize=(9.0, 6.0), dpi=100, facecolor=self.SURFACE)
        axis = figure.add_subplot(111)
        axis.set_facecolor(self.SURFACE)
        axis.axis("off")
        adjacency = self.project["graph"]["adj"]
        shown_edges = set()
        for source, neighbors in adjacency.items():
            if source not in self.node_positions:
                continue
            x1, y1 = self.node_positions[source]
            for target, relation in neighbors:
                if target not in self.node_positions:
                    continue
                edge_key = tuple(sorted((source, target)))
                if edge_key in shown_edges:
                    continue
                shown_edges.add(edge_key)
                x2, y2 = self.node_positions[target]
                on_route = edge_key in {
                    tuple(sorted(edge)) for edge in getattr(self, "active_edges", [])
                }
                dimmed = self.hovered_node and self.hovered_node not in (source, target)
                control_offset = ((sum(ord(char) for char in source + target) % 7) - 3) * 0.008
                middle_x = (x1 + x2) / 2 + control_offset
                curve = Path(
                    [(x1, y1), (middle_x, y1), (middle_x, y2), (x2, y2)],
                    [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4],
                )
                axis.add_patch(PathPatch(
                    curve,
                    fill=False,
                    edgecolor="#EF4444" if on_route else ("#cbd5df" if not self.dark_mode else "#40516b"),
                    linewidth=2.1 if on_route else 0.85,
                    alpha=1.0 if on_route else (0.08 if dimmed else 0.9),
                    zorder=1,
                ))

        for x, title in ((0.08, "AKUN"), (0.35, "AKTIVITAS"),
                         (0.64, "PERANGKAT"), (0.92, "ARTEFAK")):
            axis.axvspan(x - 0.115, x + 0.115, color="#f7f8fa" if not self.dark_mode else "#17243A",
                         zorder=0, alpha=0.65)
            axis.text(x, 0.99, title, ha="center", va="top",
                      color=self.MUTED, fontsize=8, fontweight="bold")
        for node, (x, y) in self.node_positions.items():
            color = node_colors[node]
            is_highlighted = highlighted and node in highlighted
            edge_color = (
                "#EF4444" if self.active_path and node in self.active_path
                else (self.TEAL if is_highlighted else self.SURFACE)
            )
            if node == self.selected_node:
                edge_color = self.TEAL
            if self.hovered_node and node != self.hovered_node and not (
                set(target for target, _ in adjacency.get(self.hovered_node, [])) & {node}
            ):
                alpha = 0.32
            else:
                alpha = 1.0
            marker = axis.scatter(
                [x], [y], s=620 if node in ("ACC01", "D01", "F01") else 520,
                color=color, edgecolors=edge_color,
                linewidths=2.3 if node == self.selected_node else 1.5,
                alpha=alpha, zorder=3, picker=True,
            )
            marker._forensic_node = node
            axis.text(x, y, node, ha="center", va="center", fontsize=9,
                      color="#ffffff", fontweight="bold", zorder=4, alpha=alpha)
        padding = max(0.5, 1 / max(0.55, self.zoom_level))
        axis.set_xlim(-0.02 + (1 - padding) / 2, 1.02 - (1 - padding) / 2)
        axis.set_ylim(-0.04 + (1 - padding) / 2, 1.04 - (1 - padding) / 2)
        figure.tight_layout(pad=0.6)
        self.graph_figure = figure
        self.graph_canvas = FigureCanvasTkAgg(figure, master=self.graph_area)
        self.graph_canvas.mpl_connect("pick_event", self.on_graph_pick)
        self.graph_canvas.mpl_connect("motion_notify_event", self.on_graph_hover)
        self.graph_canvas.draw()
        self.graph_canvas.get_tk_widget().pack(fill="both", expand=True)
        self.draw_minimap()
        if self.active_path and len(self.active_path) > 1:
            self.start_path_animation()

    def draw_minimap(self):
        if not hasattr(self, "minimap"):
            return
        self.minimap.delete("all")
        width, height = 132, 82
        self.minimap.create_rectangle(1, 1, width - 1, height - 1,
                                      outline=self.BORDER, fill=self.SURFACE)
        for node, (x, y) in self.node_positions.items():
            cx, cy = 7 + x * (width - 14), 8 + (1 - y) * (height - 16)
            self.minimap.create_oval(cx - 2, cy - 2, cx + 2, cy + 2,
                                     fill="#EF4444" if self.active_path and node in self.active_path
                                     else self.TEAL, outline="")

    def zoom_graph(self, factor):
        self.zoom_level = min(2.2, max(0.7, self.zoom_level * factor))
        self.draw_graph(highlighted=set(self.active_path or []))

    def on_graph_hover(self, event):
        if event.inaxes is None:
            if self.hovered_node is not None:
                self.hovered_node = None
                self.draw_graph(highlighted=set(self.active_path or []))
            return
        if event.xdata is None or event.ydata is None:
            return
        nearest = None
        nearest_distance = 0.04
        for node, (x, y) in self.node_positions.items():
            distance = ((event.xdata - x) ** 2 + (event.ydata - y) ** 2) ** 0.5
            if distance < nearest_distance:
                nearest, nearest_distance = node, distance
        if nearest != self.hovered_node:
            self.hovered_node = nearest
            self.draw_graph(highlighted=set(self.active_path or []))

    def start_path_animation(self):
        if getattr(self, "animation_job", None):
            self.root.after_cancel(self.animation_job)
            self.animation_job = None
        animation_edges = getattr(self, "active_edges", [])
        if not animation_edges:
            return
        self.animation_step = 0

        def animate():
            if not animation_edges or not self.graph_canvas:
                return
            edge_index = (self.animation_step // 14) % len(animation_edges)
            progress = (self.animation_step % 14) / 14
            source, target = animation_edges[edge_index]
            x1, y1 = self.node_positions[source]
            x2, y2 = self.node_positions[target]
            offset = ((sum(ord(char) for char in source + target) % 7) - 3) * 0.008
            mx = (x1 + x2) / 2 + offset
            t = progress
            inverse = 1 - t
            x = inverse ** 3 * x1 + 3 * inverse ** 2 * t * mx + 3 * inverse * t ** 2 * mx + t ** 3 * x2
            y = inverse ** 3 * y1 + 3 * inverse ** 2 * t * y1 + 3 * inverse * t ** 2 * y2 + t ** 3 * y2
            if self.path_dot is not None:
                self.path_dot.remove()
            self.path_dot = self.graph_figure.axes[0].scatter(
                [x], [y], s=28, color="#EF4444", edgecolors="#F1F5F9",
                linewidths=1, zorder=5,
            )
            self.graph_canvas.draw_idle()
            self.animation_step += 1
            self.animation_job = self.root.after(70, animate)

        animate()

    def on_graph_pick(self, event):
        node = getattr(event.artist, "_forensic_node", None)
        if node is None:
            return
        self.select_node(node)

    def inspect_node(self, node):
        self.selected_node = node
        self.refresh_inspector()

    def select_node(self, node):
        self.inspect_node(node)
        self.draw_graph(highlighted=set(self.active_path or []))

    def refresh_inspector(self):
        for child in self.graph_controls.winfo_children():
            child.destroy()
        self.graph_controls.configure(bg=self.SURFACE)
        if not self.selected_node:
            empty = tk.Frame(self.graph_controls, bg=self.SURFACE)
            empty.pack(fill="both", expand=True, padx=22, pady=24)
            tk.Label(empty, text="NODE INSPECTOR", fg=self.MUTED, bg=self.SURFACE,
                     font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(8, 22))
            tk.Label(empty, text="Select a node", fg=self.INK, bg=self.SURFACE,
                     font=("Segoe UI", 13, "bold")).pack(anchor="w")
            tk.Label(
                empty,
                text="Click any node on the graph to view its metadata and connected artifacts.",
                fg=self.MUTED,
                bg=self.SURFACE,
                font=("Segoe UI", 9),
                wraplength=250,
                justify="left",
            ).pack(anchor="w", pady=(6, 0))
            return

        node = self.selected_node
        registry = self.project["registry"]
        details = []
        if node in registry["devices"]:
            item = registry["devices"][node]
            kind = "PERANGKAT"
            details = [("Nama", item["name"]), ("Tipe", item["device_type"]), ("Pemilik", item["owner"])]
        elif node in registry["files"]:
            item = registry["files"][node]
            kind = "ARTEFAK FILE"
            details = [("Nama", item["name"]), ("Perangkat", item["device_id"]),
                       ("Ukuran", f"{item['size_kb']} KB")]
        elif registry_get_activity(registry, node) is not None:
            item = registry_get_activity(registry, node)
            kind = "AKTIVITAS"
            details = [("Waktu", item["timestamp"]), ("Aksi", item["action"]),
                       ("Perangkat", item["device_id"]),
                       ("File", ", ".join(item["file_ids"]) or "-")]
        elif node in self.project["accounts"]:
            item = self.project["accounts"][node]
            kind = "AKUN"
            details = [("Nama", item["name"]), ("Pemilik", item["owner"])]
        else:
            kind = "NODE"
            details = []

        header = tk.Frame(self.graph_controls, bg=self.SURFACE)
        header.pack(fill="x", padx=18, pady=(18, 12))
        tk.Label(header, text=kind, fg=self.TEAL, bg=self.SUCCESS_BG,
                 font=("Segoe UI", 7, "bold"), padx=8, pady=4).pack(anchor="w")
        tk.Label(header, text=node, fg=self.INK, bg=self.SURFACE,
                 font=("Consolas", 20, "bold")).pack(anchor="w", pady=(8, 0))
        tk.Label(header, text="SIMULATION NODE", fg=self.MUTED, bg=self.SURFACE,
                 font=("Segoe UI", 7, "bold")).pack(anchor="w", pady=(2, 0))
        tk.Frame(self.graph_controls, bg=self.BORDER, height=1).pack(fill="x", padx=18, pady=4)
        tk.Label(self.graph_controls, text="METADATA", fg=self.MUTED, bg=self.SURFACE,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=18, pady=(8, 5))
        for key, value in details:
            row = tk.Frame(self.graph_controls, bg=self.SURFACE)
            row.pack(fill="x", padx=18, pady=4)
            tk.Label(row, text=key, fg=self.MUTED, bg=self.SURFACE,
                     font=("Segoe UI", 8)).pack(side="left")
            tk.Label(row, text=value, fg=self.INK, bg=self.SURFACE,
                     font=("Consolas", 8)).pack(side="right")

        neighbors = project_related(self.project, node) or []
        connected = tk.Frame(self.graph_controls, bg=self.SURFACE)
        connected.pack(fill="both", expand=True, padx=18, pady=(12, 0))
        tk.Label(connected, text=f"CONNECTED NODES  ·  {len(neighbors)}",
                 fg=self.MUTED, bg=self.SURFACE,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(0, 7))
        for target, relation in neighbors:
            chip = tk.Button(
                connected,
                text=f"{target}    {relation}",
                command=lambda target_id=target: self.select_node(target_id),
                anchor="w",
                bg=self.SURFACE_SOFT,
                fg=self.INK,
                activebackground=self.SUCCESS_BG,
                relief="flat",
                font=("Segoe UI", 8),
                padx=9,
                pady=6,
                cursor="hand2",
            )
            chip.pack(fill="x", pady=2)
        tk.Button(
            self.graph_controls,
            text="+  Tambah relasi",
            command=self.open_relation_popover,
            bg=self.TEAL,
            fg="#ffffff",
            activebackground="#0b625c",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            pady=9,
            cursor="hand2",
        ).pack(fill="x", padx=18, pady=16)

    def path_bfs(self, source, target):
        adjacency = self.project["graph"]["adj"]
        pending = deque([(source, [source])])
        visited = {source}
        while pending:
            node, path = pending.popleft()
            if node == target:
                return path
            for neighbor, _relation in adjacency.get(node, []):
                if neighbor not in visited:
                    visited.add(neighbor)
                    pending.append((neighbor, path + [neighbor]))
        return None

    def dfs_tree_edges(self, source):
        adjacency = self.project["graph"]["adj"]
        visited = {source}
        edges = []

        def visit(node):
            for neighbor, _relation in adjacency.get(node, []):
                if neighbor not in visited:
                    visited.add(neighbor)
                    edges.append((node, neighbor))
                    visit(neighbor)

        visit(source)
        return edges

    def traverse_graph(self, mode):
        source = self.start_var.get().strip()
        target = self.target_var.get().strip()
        if source not in self.project["graph"]["adj"]:
            self.show_path_warning(f"Node awal '{source}' tidak ditemukan. Pilih node dari daftar.")
            return
        if mode == "bfs" and target:
            if target not in self.project["graph"]["adj"]:
                self.show_path_warning(f"Node tujuan '{target}' tidak ditemukan. Periksa pilihan node.")
                return
            path = self.path_bfs(source, target)
            if path is None:
                self.show_path_warning(
                    f"Tidak ada jalur {source} → {target}. Coba node tujuan lain atau reset pencarian."
                )
                return
            self.active_path = path
            self.active_edges = [
                (path[index], path[index + 1])
                for index in range(len(path) - 1)
            ]
            self.route_label.configure(
                text=f"Jalur terpendek: {' → '.join(path)} · {len(path) - 1} lompatan",
                fg=self.DANGER_FG,
                bg=self.DANGER_BG,
            )
            self.set_traversal_mode(mode)
            self.draw_graph(highlighted=set(path))
            return
        visited = project_traverse(self.project, source, mode)
        if mode == "dfs":
            self.active_edges = self.dfs_tree_edges(source)
        else:
            bfs_parent_edges = []
            adjacency = self.project["graph"]["adj"]
            queue = deque([source])
            seen = {source}
            while queue:
                node = queue.popleft()
                for neighbor, _relation in adjacency.get(node, []):
                    if neighbor not in seen:
                        seen.add(neighbor)
                        bfs_parent_edges.append((node, neighbor))
                        queue.append(neighbor)
            self.active_edges = bfs_parent_edges
        self.active_path = visited
        self.route_label.configure(
            text=f"Jejak {mode.upper()}: " + " → ".join(visited[:8])
            + (f"  … +{len(visited) - 8} simpul" if len(visited) > 8 else ""),
            fg=self.TEAL,
            bg=self.SUCCESS_BG,
        )
        self.set_traversal_mode(mode)
        self.draw_graph(highlighted=set(visited))

    def set_traversal_mode(self, mode):
        active_bg = self.TEAL
        inactive_bg = self.SURFACE_SOFT
        self.bfs_button.configure(
            bg=active_bg if mode == "bfs" else inactive_bg,
            fg="#ffffff" if mode == "bfs" else self.MUTED,
        )
        self.dfs_button.configure(
            bg=active_bg if mode == "dfs" else inactive_bg,
            fg="#ffffff" if mode == "dfs" else self.MUTED,
        )

    def show_path_warning(self, message):
        self.route_label.configure(text=f"PATH NOT FOUND  ·  {message}",
                                   fg=self.DANGER_FG, bg=self.DANGER_BG)

    def reset_graph(self):
        self.active_path = []
        self.active_edges = []
        self.zoom_level = 1.0
        self.route_label.configure(
            text="Pilih node awal dan tujuan untuk mencari jalur.",
            fg=self.TEAL,
            bg=self.SUCCESS_BG,
        )
        self.selected_node = None
        self.refresh_inspector()
        self.draw_graph()

    def open_relation_popover(self):
        popup = tk.Toplevel(self.root)
        popup.title("Tambah relasi simulasi")
        popup.transient(self.root)
        popup.geometry("360x330")
        popup.resizable(False, False)
        popup.configure(bg=self.SURFACE)
        popup.grab_set()
        tk.Label(popup, text="Tambah relasi", fg=self.INK, bg=self.SURFACE,
                 font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=18, pady=(16, 3))
        tk.Label(popup, text="Buat koneksi baru pada graph simulasi.",
                 fg=self.MUTED, bg=self.SURFACE, font=("Segoe UI", 8)).pack(
                     anchor="w", padx=18, pady=(0, 12))
        vertices = self.graph_vertices()
        if not vertices:
            tk.Label(popup, text="Belum ada node yang dapat dihubungkan.",
                     fg=self.DANGER_FG, bg=self.SURFACE, font=("Segoe UI", 9)).pack(
                         anchor="w", padx=18, pady=12)
            tk.Button(popup, text="Tutup", command=popup.destroy,
                      bg=self.TEAL, fg="#ffffff", relief="flat",
                      padx=14, pady=7).pack(anchor="e", padx=18, pady=10)
            return
        default_left = self.selected_node if self.selected_node in vertices else vertices[0]
        default_right = self.target_var.get().strip() if hasattr(self, "target_var") else ""
        if default_right not in vertices or default_right == default_left:
            default_right = next((node for node in vertices if node != default_left), vertices[0])
        left_var = tk.StringVar(value=default_left)
        right_var = tk.StringVar(value=default_right)
        label_var = tk.StringVar(value="related to")
        tk.Label(popup, text="Node A", fg=self.MUTED, bg=self.SURFACE,
                 font=("Segoe UI", 8)).pack(anchor="w", padx=18)
        ttk.Combobox(popup, textvariable=left_var, values=vertices,
                     state="readonly").pack(fill="x", padx=18, pady=(3, 10))
        tk.Label(popup, text="Node B", fg=self.MUTED, bg=self.SURFACE,
                 font=("Segoe UI", 8)).pack(anchor="w", padx=18)
        ttk.Combobox(popup, textvariable=right_var, values=vertices,
                     state="readonly").pack(fill="x", padx=18, pady=(3, 10))
        tk.Label(popup, text="Label relasi", fg=self.MUTED, bg=self.SURFACE,
                 font=("Segoe UI", 8)).pack(anchor="w", padx=18)
        tk.Entry(popup, textvariable=label_var, bg=self.SURFACE_SOFT, fg=self.INK,
                 insertbackground=self.TEAL, relief="flat", highlightthickness=1,
                 highlightbackground=self.BORDER, highlightcolor=self.TEAL).pack(
                     fill="x", padx=18, pady=(3, 12), ipady=5)
        message = tk.Label(popup, text="", bg=self.SURFACE, fg=self.DANGER_FG,
                           font=("Segoe UI", 8))
        message.pack(anchor="w", padx=18)
        tk.Button(
            popup,
            text="Tambahkan koneksi",
            command=lambda: self.add_manual_relation(
                left_var.get(), right_var.get(), label_var.get(), popup, message
            ),
            bg=self.TEAL,
            fg="#ffffff",
            activebackground="#0b625c",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            pady=8,
            cursor="hand2",
        ).pack(fill="x", padx=18, pady=(4, 14))
        popup.bind(
            "<Return>",
            lambda _event: self.add_manual_relation(
                left_var.get(), right_var.get(), label_var.get(), popup, message
            ),
        )
        popup.bind("<Escape>", lambda _event: popup.destroy())

    def add_manual_relation(self, left, right, label, popup=None, message=None):
        label = label.strip()
        if not left or not right or left == right or not label:
            if message:
                message.configure(text="Pilih dua node berbeda dan isi label relasi.")
            else:
                self.show_path_warning("Pilih dua node berbeda dan isi label relasi.")
            return
        adjacency = self.project["graph"]["adj"]
        if left not in adjacency or right not in adjacency:
            if message:
                message.configure(text="Node relasi tidak ditemukan. Pilih node dari daftar.")
            else:
                self.show_path_warning("Node relasi tidak ditemukan.")
            return
        existing = (
            (right, label) in adjacency[left]
            or (left, label) in adjacency[right]
        )
        if existing:
            if message:
                message.configure(text="Relasi ini sudah ada.")
            return
        try:
            graph_add_relation(self.project["graph"], left, right, label)
        except (KeyError, ValueError, TypeError) as error:
            if message:
                message.configure(text=f"Relasi gagal ditambahkan: {error}")
            else:
                self.show_path_warning(f"Relasi gagal ditambahkan: {error}")
            return
        if "manual_relations" not in self.project:
            self.project["manual_relations"] = []
        self.project["manual_relations"].append((left, right, label))
        stack_push(self.project["analysis_stack"], f"Relasi manual: {left} —{label}→ {right}")
        if "history" in self.project:
            stack_push(self.project["history"], f"relasi manual {left}-{right}")
        if popup:
            popup.destroy()
        if hasattr(self, "route_label"):
            self.route_label.configure(
                text=f"Relasi ditambahkan: {left} —{label}→ {right}",
                fg=self.TEAL,
                bg=self.SUCCESS_BG,
            )
        if hasattr(self, "start_combo"):
            vertices = self.graph_vertices()
            self.start_combo.configure(values=vertices)
            self.target_combo.configure(values=[""] + vertices)
        self.selected_node = left
        self.active_path = []
        self.active_edges = []
        self.update_metrics()
        self.refresh_history()
        self.refresh_inspector()
        self.draw_graph(highlighted=set(self.active_path or []))

    def build_bst_tab(self):
        title = tk.Frame(self.bst_tab, bg=self.SURFACE)
        title.pack(fill="x", padx=18, pady=(16, 8))
        tk.Label(title, text="Indeks Waktu", fg=self.INK, bg=self.SURFACE,
                 font=("Segoe UI", 16, "bold")).pack(side="left")
        tk.Label(title, text="Cari dan urutkan aktivitas berdasarkan waktu",
                 fg=self.MUTED, bg=self.SURFACE, font=("Segoe UI", 9)).pack(
                     side="left", padx=(12, 0))
        tk.Button(title, text="Kembali ke data terbaru",
                  command=self.show_latest_bst, bg=self.TEAL, fg="#ffffff",
                  activebackground="#0b625c", relief="flat",
                  font=("Segoe UI", 8, "bold"), padx=10, pady=5,
                  cursor="hand2").pack(side="right")

        summary = tk.Frame(self.bst_tab, bg=self.SURFACE)
        summary.pack(fill="x", padx=18, pady=(0, 8))
        self.bst_summary_labels = {}
        for key, label, color in (
            ("total", "SEMUA AKTIVITAS", self.TEAL),
            ("earliest", "AKTIVITAS PALING AWAL", "#10B981"),
            ("latest", "AKTIVITAS PALING AKHIR", "#F59E0B"),
            ("shown", "HASIL DITAMPILKAN", "#3B82F6"),
        ):
            card = tk.Frame(summary, bg=self.SURFACE_SOFT, padx=12, pady=8,
                            highlightbackground=self.BORDER, highlightthickness=1)
            card.pack(side="left", fill="x", expand=True, padx=(0, 8))
            value = tk.Label(card, text="-", fg=color, bg=self.SURFACE_SOFT,
                             font=("Segoe UI", 11, "bold"), anchor="w")
            value.pack(fill="x")
            tk.Label(card, text=label, fg=self.MUTED, bg=self.SURFACE_SOFT,
                     font=("Segoe UI", 7, "bold")).pack(anchor="w")
            self.bst_summary_labels[key] = value

        toolbar = tk.Frame(self.bst_tab, bg=self.SURFACE)
        toolbar.pack(fill="x", padx=18, pady=(0, 8))
        tk.Label(toolbar, text="Cari", fg=self.MUTED, bg=self.SURFACE,
                 font=("Segoe UI", 8, "bold")).pack(side="left")
        self.bst_search = tk.StringVar()
        search = tk.Entry(toolbar, textvariable=self.bst_search, width=26,
                          bg=self.SURFACE_SOFT, fg=self.INK, relief="flat",
                          highlightthickness=1, highlightbackground=self.BORDER,
                          highlightcolor=self.TEAL)
        search.pack(side="left", padx=(6, 10), ipady=5)
        search.bind("<KeyRelease>", lambda _event: self.refresh_bst_tree())

        tk.Label(toolbar, text="Jenis aksi", fg=self.MUTED, bg=self.SURFACE,
                 font=("Segoe UI", 8, "bold")).pack(side="left")
        self.bst_action_filter = tk.StringVar(value="Semua")
        action_combo = ttk.Combobox(
            toolbar,
            textvariable=self.bst_action_filter,
            values=("Semua", "Akses", "Buat", "Buka", "Ubah", "Pindahkan", "Hapus"),
            state="readonly",
            width=14,
        )
        action_combo.pack(side="left", padx=(6, 10))
        action_combo.bind("<<ComboboxSelected>>", lambda _event: self.refresh_bst_tree())

        tk.Label(toolbar, text="Urutkan", fg=self.MUTED, bg=self.SURFACE,
                 font=("Segoe UI", 8, "bold")).pack(side="left")
        self.bst_sort = tk.StringVar(value="Paling awal")
        sort_combo = ttk.Combobox(
            toolbar,
            textvariable=self.bst_sort,
            values=("Paling awal", "Paling akhir"),
            state="readonly",
            width=14,
        )
        sort_combo.pack(side="left", padx=(6, 10))
        sort_combo.bind("<<ComboboxSelected>>", lambda _event: self.refresh_bst_tree())

        tk.Button(toolbar, text="Atur ulang", command=self.reset_bst_filters,
                  bg=self.SURFACE_SOFT, fg=self.INK, relief="flat",
                  font=("Segoe UI", 8, "bold"), padx=10, pady=5,
                  cursor="hand2").pack(side="right")

        frame = tk.Frame(self.bst_tab, bg=self.SURFACE,
                         highlightbackground=self.BORDER, highlightthickness=1)
        frame.pack(fill="both", expand=True, padx=18, pady=(0, 14))
        tree = ttk.Treeview(frame, columns=("time", "id", "action", "device", "file", "account", "description"),
                            show="headings")
        self.bst_tree = tree
        for key, title, width in (
            ("time", "WAKTU", 150),
            ("id", "ID", 70),
            ("action", "AKSI", 95),
            ("device", "PERANGKAT", 90),
            ("file", "FILE", 70),
            ("account", "AKUN", 65),
            ("description", "KETERANGAN", 240),
        ):
            tree.heading(
                key,
                text=title,
                command=lambda column=key: self.sort_tree_column(tree, column, False),
            )
            tree.column(key, width=width, anchor="w")
        tree.pack(side="left", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        scrollbar.pack(side="right", fill="y")
        tree.configure(yscrollcommand=scrollbar.set)
        tree.bind("<<TreeviewSelect>>", self.open_selected_bst_activity)
        tree.tag_configure("odd", background=self.SURFACE_SOFT)
        tree.tag_configure("even", background=self.SURFACE)
        for action, color in self.ACTION_COLORS.items():
            tree.tag_configure(action, foreground=color)
        self.refresh_bst_tree()

    def sort_tree_column(self, tree, column, reverse):
        data = [(tree.set(item, column), item) for item in tree.get_children("")]
        data.sort(reverse=reverse)
        for index, (_value, item) in enumerate(data):
            tree.move(item, "", index)
            tree.item(item, tags=("even" if index % 2 == 0 else "odd",))
        tree.heading(column, command=lambda: self.sort_tree_column(tree, column, not reverse))

    def refresh_bst_tree(self):
        if not hasattr(self, "bst_tree"):
            return
        tree = self.bst_tree
        for item in tree.get_children(""):
            tree.delete(item)

        rows = project_chronology(self.project)
        query = getattr(self, "bst_search", tk.StringVar()).get().strip().lower()
        action_filter = getattr(self, "bst_action_filter", tk.StringVar(value="Semua")).get()
        action_labels = {
            "Akses": "access",
            "Buat": "create",
            "Buka": "open",
            "Ubah": "modify",
            "Pindahkan": "transfer",
            "Hapus": "delete",
        }

        filtered = []
        for timestamp, activity in rows:
            searchable = " ".join((
                timestamp,
                activity["activity_id"],
                activity["action"],
                activity["device_id"],
                activity.get("account_id", ""),
                ", ".join(activity["file_ids"]),
                activity["description"],
            )).lower()
            if query and query not in searchable:
                continue
            if action_filter != "Semua" and activity["action"] != action_labels[action_filter]:
                continue
            filtered.append((timestamp, activity))

        if getattr(self, "bst_sort", tk.StringVar(value="Paling awal")).get() == "Paling akhir":
            filtered.reverse()

        for index, (timestamp, activity) in enumerate(filtered):
            tree.insert(
                "", "end",
                iid=activity["activity_id"],
                values=(
                    timestamp,
                    activity["activity_id"],
                    activity["action"].capitalize(),
                    activity["device_id"],
                    ", ".join(activity["file_ids"]) or "-",
                    activity.get("account_id", "-"),
                    activity["description"] or "-",
                ),
                tags=("even" if index % 2 == 0 else "odd", activity["action"]),
            )
        tree.tag_configure("odd", background=self.SURFACE_SOFT)
        tree.tag_configure("even", background=self.SURFACE)

        if hasattr(self, "bst_summary_labels"):
            earliest = rows[0][0] if rows else "-"
            latest = rows[-1][0] if rows else "-"
            self.bst_summary_labels["total"].configure(text=str(len(rows)))
            self.bst_summary_labels["earliest"].configure(text=earliest)
            self.bst_summary_labels["latest"].configure(text=latest)
            self.bst_summary_labels["shown"].configure(text=str(len(filtered)))

    def reset_bst_filters(self):
        self.bst_search.set("")
        self.bst_action_filter.set("Semua")
        self.bst_sort.set("Paling awal")
        self.refresh_bst_tree()

    def show_latest_bst(self):
        rows = project_chronology(self.project)
        if not rows:
            return
        self.reset_bst_filters()
        self.bst_sort.set("Paling akhir")
        self.refresh_bst_tree()
        latest_id = rows[-1][1]["activity_id"]
        self.bst_tree.selection_set(latest_id)
        self.bst_tree.see(latest_id)

    def open_selected_bst_activity(self, _event=None):
        selected = self.bst_tree.selection()
        if not selected:
            return
        activity = project_activity_by_id(self.project, selected[0])
        if not activity:
            return

        popup = tk.Toplevel(self.root)
        popup.title("Detail aktivitas")
        popup.transient(self.root)
        popup.geometry("460x300")
        popup.configure(bg=self.SURFACE)
        popup.grab_set()

        tk.Label(popup, text=f"Detail {activity['activity_id']}",
                 fg=self.INK, bg=self.SURFACE,
                 font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=20, pady=(18, 12))

        rows = (
            ("Waktu", activity["timestamp"]),
            ("Aksi", activity["action"].capitalize()),
            ("Perangkat", activity["device_id"]),
            ("Akun", activity.get("account_id", "-")),
            ("File", ", ".join(activity["file_ids"]) or "-"),
            ("Keterangan", activity["description"] or "-"),
        )
        detail = tk.Frame(popup, bg=self.SURFACE_SOFT, padx=12, pady=8,
                          highlightbackground=self.BORDER, highlightthickness=1)
        detail.pack(fill="x", padx=20)
        for label, value in rows:
            row = tk.Frame(detail, bg=self.SURFACE_SOFT)
            row.pack(fill="x", pady=3)
            tk.Label(row, text=f"{label}:", fg=self.MUTED, bg=self.SURFACE_SOFT,
                     width=12, anchor="w", font=("Segoe UI", 8, "bold")).pack(side="left")
            tk.Label(row, text=value, fg=self.INK, bg=self.SURFACE_SOFT,
                     anchor="w", justify="left", wraplength=300,
                     font=("Segoe UI", 9)).pack(side="left", fill="x", expand=True)

        tk.Button(popup, text="Tutup", command=popup.destroy,
                  bg=self.TEAL, fg="#ffffff", activebackground="#0b625c",
                  relief="flat", font=("Segoe UI", 9, "bold"), pady=7,
                  cursor="hand2").pack(anchor="e", padx=20, pady=(14, 18))

    def build_history_tab(self):
        title = tk.Frame(self.history_tab, bg=self.SURFACE)
        title.pack(fill="x", padx=18, pady=(16, 8))
        tk.Label(
            title,
            text="Jejak investigasi — Stack (LIFO)",
            fg=self.INK,
            bg=self.SURFACE,
            font=("Segoe UI", 16, "bold"),
        ).pack(side="left")
        tk.Button(
            title,
            text="+ Tambah catatan",
            command=self.open_add_analysis_note,
            bg=self.TEAL,
            fg="#ffffff",
            activebackground="#0b625c",
            relief="flat",
            font=("Segoe UI", 8, "bold"),
            padx=12,
            pady=6,
            cursor="hand2",
        ).pack(side="right", padx=(6, 0))
        tk.Button(
            title,
            text="Lihat semua data",
            command=self.open_project_data,
            bg=self.SURFACE_SOFT,
            fg=self.INK,
            activebackground=self.BORDER,
            relief="flat",
            font=("Segoe UI", 8, "bold"),
            padx=12,
            pady=6,
            cursor="hand2",
        ).pack(side="right")
        tk.Label(
            self.history_tab,
            text=(
                "Stack bekerja dengan prinsip LIFO: catatan terbaru berada di paling atas "
                "dan menjadi entri pertama yang dapat dihapus."
            ),
            fg=self.MUTED,
            bg=self.SURFACE,
            font=("Segoe UI", 9),
            wraplength=900,
            justify="left",
        ).pack(anchor="w", padx=18, pady=(0, 8))

        stack_help = tk.Frame(
            self.history_tab,
            bg=self.WARNING_BG,
            highlightbackground=self.BORDER,
            highlightthickness=1,
            padx=12,
            pady=8,
        )
        stack_help.pack(fill="x", padx=18, pady=(0, 8))
        tk.Label(
            stack_help,
            text="CARA MEMBACA",
            fg=self.WARNING_FG,
            bg=self.WARNING_BG,
            font=("Segoe UI", 8, "bold"),
        ).pack(side="left", padx=(0, 8))
        tk.Label(
            stack_help,
            text=(
                "TERATAS = catatan terbaru. “Hapus entri teratas” hanya menghapus "
                "catatan dari log, tidak membatalkan aktivitas atau relasi proyek."
            ),
            fg=self.INK,
            bg=self.WARNING_BG,
            font=("Segoe UI", 8),
            justify="left",
            wraplength=850,
        ).pack(side="left", fill="x", expand=True)

        summary = tk.Frame(self.history_tab, bg=self.SURFACE)
        summary.pack(fill="x", padx=18, pady=(0, 8))
        self.history_summary_labels = {}
        for key, label, color in (
            ("total", "TOTAL LANGKAH", self.TEAL),
            ("activity", "AKTIVITAS", "#10B981"),
            ("relation", "RELASI", "#3B82F6"),
            ("note", "CATATAN", "#F59E0B"),
        ):
            card = tk.Frame(summary, bg=self.SURFACE_SOFT, padx=12, pady=8,
                            highlightbackground=self.BORDER, highlightthickness=1)
            card.pack(side="left", fill="x", expand=True, padx=(0, 8))
            value = tk.Label(card, text="0", fg=color, bg=self.SURFACE_SOFT,
                             font=("Segoe UI", 15, "bold"))
            value.pack(anchor="w")
            tk.Label(card, text=label, fg=self.MUTED, bg=self.SURFACE_SOFT,
                     font=("Segoe UI", 7, "bold")).pack(anchor="w")
            self.history_summary_labels[key] = value

        toolbar = tk.Frame(self.history_tab, bg=self.SURFACE)
        toolbar.pack(fill="x", padx=18, pady=(0, 8))
        tk.Label(toolbar, text="Cari", fg=self.MUTED, bg=self.SURFACE,
                 font=("Segoe UI", 8, "bold")).pack(side="left")
        self.history_search = tk.StringVar()
        search = tk.Entry(toolbar, textvariable=self.history_search, width=34,
                          bg=self.SURFACE_SOFT, fg=self.INK, relief="flat",
                          highlightthickness=1, highlightbackground=self.BORDER,
                          highlightcolor=self.TEAL)
        search.pack(side="left", padx=(6, 10), ipady=5)
        search.bind("<KeyRelease>", lambda _event: self.refresh_history())

        self.history_filter = tk.StringVar(value="Semua")
        for label in ("Semua", "Aktivitas", "Relasi", "Catatan"):
            tk.Radiobutton(
                toolbar,
                text=label,
                variable=self.history_filter,
                value=label,
                command=self.refresh_history,
                indicatoron=False,
                bg=self.SURFACE_SOFT,
                fg=self.MUTED,
                selectcolor=self.BLUE,
                activebackground=self.BORDER,
                relief="flat",
                padx=8,
                pady=5,
                font=("Segoe UI", 8, "bold"),
            ).pack(side="left", padx=(0, 5))

        tk.Button(toolbar, text="Hapus entri teratas", command=self.undo_history_step,
                  bg=self.WARNING_BG, fg=self.WARNING_FG, relief="flat",
                  font=("Segoe UI", 8, "bold"), padx=10, pady=5,
                  cursor="hand2").pack(side="right")

        self.history_container = tk.Frame(
            self.history_tab,
            bg=self.SURFACE,
            highlightthickness=1,
            highlightbackground=self.BORDER,
        )
        self.history_container.pack(fill="both", expand=True, padx=18, pady=(0, 14))
        self.refresh_history()

    def refresh_history(self):
        if not hasattr(self, "history_container"):
            return
        for child in self.history_container.winfo_children():
            child.destroy()
        notes = stack_to_list(self.project["analysis_stack"])

        if hasattr(self, "history_summary_labels"):
            categories = {
                "activity": sum(1 for note in notes if "aktivitas" in note.lower()),
                "relation": sum(1 for note in notes if "relasi" in note.lower()),
                "note": sum(1 for note in notes if "catatan" in note.lower()),
            }
            self.history_summary_labels["total"].configure(text=str(len(notes)))
            self.history_summary_labels["activity"].configure(text=str(categories["activity"]))
            self.history_summary_labels["relation"].configure(text=str(categories["relation"]))
            self.history_summary_labels["note"].configure(text=str(categories["note"]))

        query = getattr(self, "history_search", tk.StringVar()).get().strip().lower()
        selected_filter = getattr(self, "history_filter", tk.StringVar(value="Semua")).get()
        filtered = []
        for stack_index, note in enumerate(notes):
            lower = note.lower()
            if query and query not in lower:
                continue
            if selected_filter == "Aktivitas" and "aktivitas" not in lower:
                continue
            if selected_filter == "Relasi" and "relasi" not in lower:
                continue
            if selected_filter == "Catatan" and "catatan" not in lower:
                continue
            filtered.append((stack_index, note))

        if not filtered:
            empty = tk.Frame(self.history_container, bg=self.SURFACE)
            empty.pack(expand=True, pady=36)
            tk.Label(empty, text="Tidak ada langkah yang cocok.",
                     fg=self.INK, bg=self.SURFACE,
                     font=("Segoe UI", 11, "bold")).pack()
            tk.Label(empty, text='Coba ubah pencarian atau pilih kategori "Semua".',
                     fg=self.MUTED, bg=self.SURFACE,
                     font=("Segoe UI", 9)).pack(pady=(5, 0))
            return

        for display_index, (stack_index, item) in enumerate(filtered):
            lower = item.lower()
            if "relasi" in lower:
                category = "Relasi"
                accent = self.BLUE
            elif "aktivitas" in lower:
                category = "Aktivitas"
                accent = self.TEAL
            elif "catatan" in lower:
                category = "Catatan"
                accent = "#F59E0B"
            else:
                category = "Penelusuran"
                accent = self.TEAL

            row = tk.Frame(
                self.history_container,
                bg=self.SUCCESS_BG
                if stack_index == 0 else self.SURFACE,
                padx=16,
                pady=12,
                cursor="hand2",
                highlightbackground=self.BORDER,
                highlightthickness=1,
            )
            row.pack(fill="x", padx=12, pady=(12 if display_index == 0 else 0, 5))
            marker = tk.Canvas(row, width=28, height=28,
                               bg=row.cget("bg"), highlightthickness=0)
            marker.pack(side="left", padx=(0, 12))
            if display_index < len(filtered) - 1:
                marker.create_line(13, 16, 13, 28, fill=self.BORDER, width=2)
            marker.create_oval(7, 3, 19, 15,
                               fill=accent,
                               outline="")
            detail = tk.Frame(row, bg=row.cget("bg"))
            detail.pack(side="left", fill="x", expand=True)
            tk.Label(detail, text=category.upper(), fg=accent, bg=row.cget("bg"),
                     font=("Segoe UI", 7, "bold")).pack(anchor="w")
            if stack_index == 0:
                tk.Label(detail, text="TERATAS · TERBARU", fg=self.TEAL,
                         bg=row.cget("bg"),
                         font=("Segoe UI", 7, "bold")).pack(anchor="w", pady=(2, 0))
            tk.Label(detail, text=item, fg=self.INK, bg=row.cget("bg"),
                     font=("Segoe UI", 10, "bold" if stack_index == 0 else "normal")).pack(anchor="w")
            position = stack_index + 1
            tk.Label(detail, text=f"Posisi stack #{position}",
                     fg=self.MUTED, bg=row.cget("bg"),
                     font=("Consolas", 8)).pack(anchor="w", pady=(4, 0))
            callback = lambda _event, note=item, stack_position=position: self.open_history_detail(
                note, stack_position
            )
            for widget in (row, marker, detail, *detail.winfo_children()):
                widget.bind("<Button-1>", callback)

    def open_add_analysis_note(self):
        popup = tk.Toplevel(self.root)
        popup.title("Tambah catatan investigasi")
        popup.transient(self.root)
        popup.geometry("460x260")
        popup.configure(bg=self.SURFACE)
        popup.grab_set()

        tk.Label(popup, text="Catatan baru", fg=self.INK, bg=self.SURFACE,
                 font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=20, pady=(18, 4))
        tk.Label(popup,
                 text="Tuliskan temuan atau tindakan yang ingin diingat.",
                 fg=self.MUTED, bg=self.SURFACE, font=("Segoe UI", 9)).pack(
                     anchor="w", padx=20)

        note_var = tk.StringVar()
        entry = tk.Entry(popup, textvariable=note_var, bg=self.SURFACE_SOFT,
                         fg=self.INK, relief="flat", highlightthickness=1,
                         highlightbackground=self.BORDER, highlightcolor=self.TEAL,
                         font=("Segoe UI", 10))
        entry.pack(fill="x", padx=20, pady=(14, 8), ipady=8)
        entry.focus_set()

        message = tk.Label(popup, text="", fg=self.DANGER_FG, bg=self.SURFACE,
                           font=("Segoe UI", 8))
        message.pack(anchor="w", padx=20)

        def save_note(_event=None):
            note = note_var.get().strip()
            if not note:
                message.configure(text="Catatan tidak boleh kosong.")
                entry.focus_set()
                return
            stack_push(self.project["analysis_stack"], f"Catatan analis: {note}")
            popup.destroy()
            self.update_metrics()
            self.refresh_history()

        tk.Button(popup, text="Simpan catatan", command=save_note,
                  bg=self.TEAL, fg="#ffffff", activebackground="#0b625c",
                  relief="flat", font=("Segoe UI", 9, "bold"), pady=8,
                  cursor="hand2").pack(fill="x", padx=20, pady=(8, 16))
        popup.bind("<Return>", save_note)
        popup.bind("<Escape>", lambda _event: popup.destroy())

    def undo_history_step(self):
        notes = stack_to_list(self.project["analysis_stack"])
        if not notes:
            messagebox.showinfo("Tidak ada langkah",
                                "Belum ada entri log yang dapat dihapus.",
                                parent=self.root)
            return
        if not messagebox.askyesno(
            "Hapus entri teratas",
            "Hapus catatan terbaru dari log analisis?\n\n"
            "Data aktivitas dan relasi proyek tidak akan berubah.",
            parent=self.root,
        ):
            return
        removed = stack_pop(self.project["analysis_stack"])
        self.update_metrics()
        self.refresh_history()
        messagebox.showinfo(
            "Entri log dihapus",
            f"Catatan ini dihapus dari log:\n\n{removed}\n\n"
            "Data aktivitas dan relasi proyek tidak berubah.",
            parent=self.root,
        )

    def open_project_data(self):
        popup = tk.Toplevel(self.root)
        popup.title("Semua data proyek")
        popup.transient(self.root)
        popup.geometry("760x560")
        popup.configure(bg=self.SURFACE)
        popup.grab_set()

        tk.Label(
            popup,
            text="Data proyek simulasi",
            fg=self.INK,
            bg=self.SURFACE,
            font=("Segoe UI", 14, "bold"),
        ).pack(anchor="w", padx=18, pady=(16, 10))

        frame = tk.Frame(
            popup,
            bg=self.SURFACE,
            highlightbackground=self.BORDER,
            highlightthickness=1,
        )
        frame.pack(fill="both", expand=True, padx=18, pady=(0, 12))

        text = tk.Text(
            frame,
            bg=self.SURFACE,
            fg=self.INK,
            relief="flat",
            highlightthickness=0,
            wrap="word",
            font=("Consolas", 9),
            padx=12,
            pady=12,
        )
        text.pack(side="left", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=text.yview)
        scrollbar.pack(side="right", fill="y")
        text.configure(yscrollcommand=scrollbar.set)

        chronology = project_chronology(self.project)
        activity_rows = [activity for _timestamp, activity in chronology]
        action_counts = {}
        device_counts = {}
        for activity in activity_rows:
            action_counts[activity["action"]] = action_counts.get(activity["action"], 0) + 1
            device_counts[activity["device_id"]] = device_counts.get(activity["device_id"], 0) + 1
        top_action = max(action_counts, key=action_counts.get) if action_counts else "-"
        top_device = max(device_counts, key=device_counts.get) if device_counts else "-"
        relation_count = sum(
            len(neighbors)
            for neighbors in self.project["graph"]["adj"].values()
        ) // 2
        period = (
            f"{chronology[0][0]} sampai {chronology[-1][0]}"
            if chronology else "Tidak ada aktivitas"
        )

        lines = [
            "RINGKASAN TEMUAN",
            f"- Total aktivitas: {len(activity_rows)}",
            f"- Rentang waktu: {period}",
            f"- Perangkat paling aktif: {top_device} ({device_counts.get(top_device, 0)} aktivitas)",
            f"- Aksi paling sering: {top_action} ({action_counts.get(top_action, 0)} aktivitas)",
            f"- Jumlah relasi unik: {relation_count}",
            "",
            "PERANGKAT",
        ]
        for device_id, device in self.project["registry"]["devices"].items():
            lines.append(
                f"- {device_id} | {device['name']} | {device['device_type']} | {device['owner']}"
            )

        lines.extend(["", "FILE ARTEFAK"])
        for file_id, file_item in self.project["registry"]["files"].items():
            lines.append(
                f"- {file_id} | {file_item['name']} | perangkat {file_item['device_id']} "
                f"| {file_item['size_kb']} KB"
            )

        lines.extend(["", "AKTIVITAS"])
        for timestamp, activity in project_chronology(self.project):
            file_ids = ", ".join(activity["file_ids"]) or "-"
            lines.append(
                f"- {timestamp} | {activity['activity_id']} | {activity['device_id']} "
                f"| {activity['action']} | file {file_ids} | {activity['description']}"
            )

        lines.extend(["", "LOG ANALISIS"])
        for index, note in enumerate(stack_to_list(self.project["analysis_stack"]), start=1):
            lines.append(f"- {index}. {note}")

        text.insert("1.0", "\n".join(lines))
        text.configure(state="disabled")

        tk.Button(
            popup,
            text="Tutup",
            command=popup.destroy,
            bg=self.TEAL,
            fg="#ffffff",
            activebackground="#0b625c",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=14,
            pady=7,
            cursor="hand2",
        ).pack(anchor="e", padx=18, pady=(0, 14))

    def open_history_detail(self, item, step):
        popup = tk.Toplevel(self.root)
        popup.title("Detail entri stack")
        popup.transient(self.root)
        popup.geometry("420x220")
        popup.configure(bg=self.SURFACE)
        popup.grab_set()

        tk.Label(
            popup,
            text=f"POSISI STACK #{step}",
            fg=self.TEAL,
            bg=self.SUCCESS_BG,
            font=("Segoe UI", 8, "bold"),
            padx=8,
            pady=4,
        ).pack(anchor="w", padx=20, pady=(18, 10))
        tk.Label(
            popup,
            text=item,
            fg=self.INK,
            bg=self.SURFACE,
            font=("Segoe UI", 12, "bold"),
            wraplength=380,
            justify="left",
        ).pack(anchor="w", padx=20)
        tk.Label(
            popup,
            text="Entri teratas adalah catatan terbaru dan akan dihapus lebih dahulu.",
            fg=self.MUTED,
            bg=self.SURFACE,
            font=("Consolas", 9),
        ).pack(anchor="w", padx=20, pady=(8, 18))
        tk.Button(
            popup,
            text="Tutup",
            command=popup.destroy,
            bg=self.TEAL,
            fg="#ffffff",
            activebackground="#0b625c",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=14,
            pady=7,
            cursor="hand2",
        ).pack(anchor="e", padx=20, pady=(0, 18))


def run_gui():
    root = tk.Tk()
    ForensicWorkbench(root)
    root.mainloop()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Digital Forensic Timeline Simulator")
    parser.add_argument("--console", action="store_true", help="jalankan versi teks tanpa GUI")
    args = parser.parse_args()
    if args.console:
        main()
    else:
        run_gui()
