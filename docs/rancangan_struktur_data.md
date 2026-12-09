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
- Doubly Linked List: `dll_append`, `dll_append_sorted`, `dll_is_empty`, `dll_first`, `dll_last`, `dll_find_node`, `dll_find_all`, `dll_get_at`, `dll_step`, `dll_window`, `dll_next`, `dll_prev`, `dll_remove_node`, `dll_reverse_list`
- Stack: `stack_push`, `stack_pop`, `stack_peek`, `stack_to_list`
- Queue: `queue_enqueue`, `queue_dequeue`
- BST: `bst_insert`, `bst_is_empty`, `bst_len`, `bst_contains`, `bst_search`, `bst_min`, `bst_max`, `bst_floor`, `bst_ceiling`, `bst_find_all`, `bst_inorder`, `bst_range`, `bst_height`
- Graph: `graph_add_relation`, `graph_neighbors`, `graph_bfs`, `graph_dfs`

## Operasi pencarian dan kompleksitas

Dengan `h` sebagai tinggi BST, `k` sebagai jumlah hasil, dan `n` sebagai jumlah node atau elemen:

| Operasi | Struktur | Kompleksitas |
| --- | --- | --- |
| `bst_contains`, `bst_search`, `bst_floor`, `bst_ceiling`, `bst_min`, `bst_max` | BST | O(h), rata-rata O(log n), terburuk O(n) |
| `bst_range` | BST | O(h + k) pada pohon seimbang; terburuk O(n) |
| `bst_find_all`, `bst_inorder`, `bst_height` | BST | O(n) |
| `dll_find_node`, `dll_find_all` | DLL | O(n) |
| `dll_get_at` | DLL | O(min(i, n - i)) untuk posisi `i` |
| `dll_step`, `dll_window` | DLL | O(jumlah langkah atau elemen jendela) |
| `project_filter_activities`, `project_search_text` | DLL dan BST | O(n) |
| `project_navigate_step`, `project_window` | DLL | O(n) untuk mencari ID, lalu O(jumlah langkah atau jendela) |

## Skenario uji yang dicakup

- Timestamp sama tampil bersama dan terurut (`test_duplicate_timestamp_groups_events`)
- Inorder BST menghasilkan urutan waktu (`test_inorder_is_sorted_by_time`)
- Pencarian timestamp yang tidak ada mengembalikan None (`test_search_found_and_missing`)
- Tinggi BST dengan 1.100 level dihitung tanpa rekursi (`test_bst_height_handles_deep_tree`)
- Rentang 101 timestamp acak dicocokkan dengan brute force; batas rentang, nilai duplikat, floor, ceiling, dan salinan hasil pencarian diverifikasi (`test_bst_*`)
- DLL diuji untuk sisip head/tengah/tail, list kosong, hapus elemen terakhir, indeks dua arah, langkah, dan jendela di ujung (`test_dll_*`)
- Layanan timeline diuji untuk batas waktu, navigasi, filter gabungan, pencarian teks, dan kesesuaian urutan BST dengan DLL (`test_project_*`)
- Graph hanya memuat relasi yang dimasukkan (`test_relation_is_undirected`, `test_duplicate_relation_not_added`)
- Penambahan yang gagal tidak mengubah struktur apa pun (`test_failed_add_leaves_structures_unchanged`)

## Diagram: graph relasi dari skenario panduan

```
D01 ──dilakukan pada── A (create) ──menyentuh── F01
 │                                              │
 └────────────────────tersimpan di──────────────┘
```
