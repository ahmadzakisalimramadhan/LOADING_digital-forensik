# Digital Forensic Timeline Simulator (versi tanpa OOP)

Program CLI Python untuk menyusun kronologi bukti digital dalam **kasus fiktif**.
Data yang diolah hanya dataset simulasi. Program tidak melakukan akuisisi atau
pemeriksaan perangkat nyata, dan hasilnya bukan bukti sah.

Kelompok 11 · Praktikum Struktur Data · Kelas B

Versi ini tidak memakai class. Setiap struktur data direpresentasikan sebagai
dictionary dan dioperasikan lewat fungsi. Fungsi-fungsinya dinamai dengan
awalan jenis struktur, misalnya `al_add`, `dll_append_sorted`, `bst_insert`.

## Anggota dan pembagian tugas

| Anggota | Tanggung jawab |
| --- | --- |
| Ahmad Zaki Salim Ramadhan | Model data, Array List, Dictionary, Set (`models/data_model.py`, `structures/array_list.py`, `services/artifact_registry.py`) |
| M. Rizki Mabhut | BST timestamp, Doubly Linked List timeline, pencarian (`structures/tree.py`, `structures/linked_list.py`) |
| Saiful Rizal | Graph relasi, Stack riwayat, Queue untuk BFS (`structures/graph.py`, `structures/stack.py`, `structures/queue.py`) |

Integrasi di `services/project_service.py` dan `main.py` dikerjakan bersama.

## Struktur folder

```
mini_project/
├── main.py                    # menu CLI
├── models/
│   ├── data_model.py          # make_device, make_file, make_activity (validasi)
│   └── node.py                # new_node, new_dnode, new_bst_node
├── structures/
│   ├── array_list.py          # al_*
│   ├── linked_list.py         # dll_*
│   ├── stack.py               # stack_*
│   ├── queue.py               # queue_*
│   ├── tree.py                # bst_*
│   └── graph.py               # graph_*
├── services/
│   ├── artifact_registry.py   # registry_*  (dict + set + array list)
│   └── project_service.py     # project_*   (menggabungkan semua struktur)
├── data/sample_dataset.py     # dataset simulasi fiktif
├── tests/test_all.py          # 42 pengujian
└── docs/rancangan_struktur_data.md
```

## Cara menjalankan

Membutuhkan Python 3.9 atau lebih baru, tanpa library tambahan. Jalankan dari folder `mini_project`:

```bash
python main.py
python tests/test_all.py
```

## Menu

| No | Fitur | Struktur yang dipakai |
| --- | --- | --- |
| 1 | Muat dataset simulasi | semua struktur |
| 2 | Tambah aktivitas (ID dibuat otomatis) | semua struktur, validasi lebih dulu |
| 3 | Tampilkan kronologi | BST inorder |
| 4 | Cari aktivitas berdasarkan ID | Array List (pencarian linear) |
| 5 | Cari aktivitas pada waktu tertentu | BST search |
| 6 | Cari aktivitas dalam rentang waktu | BST range search |
| 7 | Navigasi sebelum/sesudah | Doubly Linked List |
| 8 | Telusuri relasi artefak | Graph, BFS (Queue) atau DFS (Stack) |
| 9 | Riwayat analisis terakhir | Stack |

## Penanganan kasus khusus

- Input kosong atau format waktu salah: program meminta input ulang.
- Data tidak ditemukan: pesan yang jelas.
- Timestamp sama: disimpan dalam satu node BST sebagai daftar, dan urutan masuk dipertahankan.
- Relasi duplikat: tidak dicatat dua kali.
- Penambahan yang gagal: tidak ada struktur yang berubah.
- Ctrl+D atau Ctrl+C: program keluar dengan rapi.

## Batasan

- Data hanya tersimpan selama program berjalan.
- Tidak ada menu untuk menghapus aktivitas.
