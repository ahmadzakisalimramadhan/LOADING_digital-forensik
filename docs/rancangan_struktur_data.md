# Dokumen Rancangan Struktur Data
Kelompok 11 · Digital Forensic Timeline Simulator (versi tanpa OOP)

## Cara merepresentasikan struktur tanpa class

Setiap struktur adalah dictionary dengan field yang jelas, misalnya
`{"root": ..., "count": ...}` untuk BST. Node juga berupa dictionary,
misalnya `{"value": ..., "next": ...}`. Operasi ditulis sebagai fungsi yang
menerima struktur sebagai argumen pertama. Dengan begitu tidak ada state
tersembunyi, dan setiap perubahan terlihat di pemanggilnya.

## Ringkasan pilihan

| Kebutuhan | Struktur | Alasan | Kompleksitas utama |
| --- | --- | --- | --- |
| Metadata perangkat dan file berdasarkan ID | Dictionary | Akses langsung berdasarkan kunci | rata-rata O(1) |
| ID aktivitas unik, kategori aksi | Set | Mencegah duplikasi, cek cepat | O(1) |
| Kumpulan aktivitas untuk pencarian ID | Array List | Penyimpanan berurutan | cari O(n), tambah O(1) amortisasi |
| Timeline terurut dan navigasi dua arah | Doubly Linked List | Sisip terurut, prev dan next | sisip O(n), navigasi O(1) |
| Riwayat analisis | Stack | LIFO | push dan pop O(1) |
| Pencarian waktu dan rentang | BST (key = timestamp) | Search, range, dan inorder terurut | rata-rata O(log n), terburuk O(n) |
| Relasi perangkat, file, aktivitas | Graph (adjacency list) | Menelusuri hubungan antarartefak | O(V + E) untuk BFS dan DFS |
| Antrean BFS | Queue | FIFO | O(1) |

## Keputusan desain penting

1. Timestamp format `YYYY-MM-DD HH:MM` dapat dibandingkan sebagai teks, dan urutannya sama dengan urutan waktu.
2. Timestamp sama disimpan sebagai daftar dalam satu node BST, sehingga tidak ada data yang hilang.
3. BST dipakai untuk pencarian dan rentang, DLL dipakai untuk navigasi. Keduanya diisi bersamaan oleh `project_add_activity`.
4. Validasi dilakukan di registry sebelum struktur lain diubah.
5. Graph tak-berarah karena keterkaitan antarbukti tidak punya arah sebab-akibat.

## Operasi yang diimplementasikan

- Array List: `al_add`, `al_get`, `al_update`, `al_remove`, `al_find`
- Doubly Linked List: `dll_append`, `dll_append_sorted`, `dll_find_node`, `dll_next`, `dll_prev`, `dll_remove_node`, `dll_reverse_list`
- Stack: `stack_push`, `stack_pop`, `stack_peek`, `stack_to_list`
- Queue: `queue_enqueue`, `queue_dequeue`
- BST: `bst_insert`, `bst_search`, `bst_inorder`, `bst_range`, `bst_height`
- Graph: `graph_add_relation`, `graph_neighbors`, `graph_bfs`, `graph_dfs`

## Skenario uji yang dicakup

- Timestamp sama tampil bersama dan terurut (`test_duplicate_timestamp_groups_events`)
- Inorder BST menghasilkan urutan waktu (`test_inorder_is_sorted_by_time`)
- Pencarian timestamp yang tidak ada mengembalikan None (`test_search_found_and_missing`)
- Graph hanya memuat relasi yang dimasukkan (`test_relation_is_undirected`, `test_duplicate_relation_not_added`)
- Penambahan yang gagal tidak mengubah struktur apa pun (`test_failed_add_leaves_structures_unchanged`)

## Diagram: graph relasi dari skenario panduan

```
D01 ──dilakukan pada── A (create) ──menyentuh── F01
 │                                              │
 └────────────────────tersimpan di──────────────┘
```
