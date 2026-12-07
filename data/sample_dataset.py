"""Dataset simulasi FIKTIF: 3 perangkat, 5 file, 16 aktivitas.
Beberapa aktivitas sengaja memakai timestamp sama untuk menguji kasus khusus."""
from models.data_model import make_activity, make_device, make_file
from services.project_service import project_add_activity, project_add_device, project_add_file

DEVICES = [
    make_device("D01", "Laptop Analis", "laptop", "Pemilik Fiktif A"),
    make_device("D02", "Ponsel Pribadi", "smartphone", "Pemilik Fiktif A"),
    make_device("D03", "Flashdisk Kantor", "usb", "Pegawai Fiktif B"),
]

FILES = [
    make_file("F01", "laporan_kas.xlsx", "D01", 240),
    make_file("F02", "foto_gudang.jpg", "D02", 1850),
    make_file("F03", "log_transfer.csv", "D01", 78),
    make_file("F04", "catatan_rapat.txt", "D03", 12),
    make_file("F05", "rekap_stok.xlsx", "D03", 410),
]

ACTIVITIES = [
    make_activity("A001", "2026-11-10 08:30", "D01", "create", ["F01"], "Membuat laporan kas awal"),
    make_activity("A002", "2026-11-10 08:45", "D02", "access", ["F02"], "Membuka foto gudang"),
    make_activity("A003", "2026-11-10 09:00", "D01", "modify", ["F01"], "Mengubah saldo kas"),
    make_activity("A004", "2026-11-10 09:00", "D03", "open", ["F04"], "Membuka catatan rapat"),
    make_activity("A005", "2026-11-10 09:15", "D01", "create", ["F03"], "Membuat log transfer"),
    make_activity("A006", "2026-11-10 09:20", "D02", "access", ["F02"], "Melihat ulang foto"),
    make_activity("A007", "2026-11-10 09:40", "D03", "create", ["F05"], "Membuat rekap stok"),
    make_activity("A008", "2026-11-10 09:45", "D03", "modify", ["F05"], "Memperbarui rekap stok"),
    make_activity("A009", "2026-11-10 10:00", "D01", "open", ["F01"], "Membuka laporan kas"),
    make_activity("A010", "2026-11-10 10:05", "D03", "delete", ["F04"], "Menghapus catatan rapat"),
    make_activity("A011", "2026-11-10 10:30", "D01", "transfer", ["F03"], "Mengirim log ke server simulasi"),
    make_activity("A012", "2026-11-10 10:45", "D02", "create", ["F02"], "Mengambil foto gudang ulang"),
    make_activity("A013", "2026-11-10 11:00", "D01", "modify", ["F03"], "Menambah catatan pada log"),
    make_activity("A014", "2026-11-10 11:00", "D03", "access", ["F05"], "Membuka rekap stok"),
    make_activity("A015", "2026-11-10 11:20", "D01", "delete", ["F03"], "Menghapus salinan log"),
    make_activity("A016", "2026-11-10 11:30", "D02", "transfer", ["F02"], "Menyimpan salinan foto"),
]


def load_sample(project):
    """Memuat seluruh dataset ke project. Mengembalikan jumlah aktivitas."""
    for d in DEVICES:
        project_add_device(project, d)
    for f in FILES:
        project_add_file(project, f)
    for a in ACTIVITIES:
        project_add_activity(project, a)
    return len(ACTIVITIES)
