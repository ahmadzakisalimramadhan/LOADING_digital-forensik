# LOADING digital forensik

Proyek ini memodelkan data simulasi digital forensik menggunakan fungsi dan
struktur dictionary Python. Implementasinya prosedural: tidak memakai class
atau metode OOP. Data contoh harus bersifat fiktif.

## Metadata

Metadata adalah informasi yang menjelaskan suatu objek, bukan isi objeknya.
Pada proyek ini:

- Metadata perangkat disimpan sebagai dictionary dengan `device_id`, `name`,
  `device_type`, dan `owner`.
- Metadata file disimpan dengan `file_id`, `name`, `device_id`, dan `size_kb`.
  `device_id` menghubungkan file dengan perangkat tempat file tersebut berada.
- Aktivitas memuat `activity_id`, `timestamp`, `device_id`, `action`,
  `file_ids`, dan `description`.

Fungsi `make_device`, `make_file`, dan `make_activity` memvalidasi data dan
mengembalikan dictionary. Fungsi tersebut tidak membaca atau mengubah isi file
atau perangkat sungguhan.

## Array List, Dictionary, dan Set

- **Array List** adalah list Python yang menyimpan aktivitas sesuai urutan.
  Aktivitas ditambahkan dengan `append`, dapat dicari berdasarkan ID, dan
  disusun berdasarkan timestamp untuk menampilkan kronologi.
- **Dictionary** pada registry memetakan ID perangkat/file ke metadata, agar
  pencarian berdasarkan ID langsung dan sederhana.
- **Set** menyimpan ID aktivitas dan jenis aksi unik, sehingga duplikasi dapat
  dicegah dan jenis aksi yang sudah muncul dapat dihitung.

## Contoh penggunaan

```python
from models.data_model import make_activity, make_device, make_file
from services.project_service import (
    project_add_activity,
    project_add_device,
    project_add_file,
    project_chronology,
    project_new,
    project_next_activity_id,
)

project = project_new()
device = make_device("D001", "Laptop Lab", "laptop", "Tim Forensik")
project_add_device(project, device)

file_item = make_file("F001", "log.txt", "D001", 12)
project_add_file(project, file_item)

activity = make_activity(
    project_next_activity_id(project),
    "2026-11-29 10:30",
    "D001",
    "access",
    ["F001"],
    "Contoh aktivitas fiktif",
)
project_add_activity(project, activity)
print(project_chronology(project))
```

## Menjalankan contoh

Aktifkan virtual environment terlebih dahulu, lalu jalankan contoh di atas dari
folder proyek.

## Menjalankan aplikasi GUI

GUI menggunakan Tkinter dan Matplotlib. Tkinter umumnya sudah disertakan dengan
Python. Workbench menyediakan navigasi samping untuk timeline, graph relasi
interaktif (BFS/DFS), indeks waktu BST, dan jejak analisis Stack. Graph
menampilkan metadata saat node dipilih, pencarian jalur, zoom/minimap, serta
penambahan relasi melalui popover. Timeline tersedia sebagai swimlane dan
indeks waktu dapat diurutkan dari header kolom. Tekan Ctrl+1 sampai Ctrl+4
untuk berpindah tampilan; Ctrl+K membuka command palette. Tema terang/gelap
dan component sheet tersedia dari antarmuka. Instal Matplotlib dengan:

```bash
pip install -r requirements.txt
python main.py
```

Untuk tetap memakai versi teks:

```bash
python main.py --console
```
