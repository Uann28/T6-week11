# Tugas 6 (Week 11) - Threading & REST API PySide6

Aplikasi desktop "Post Manager" yang dibuat menggunakan PySide6 untuk mengelola data *post* ke sebuah REST API. Aplikasi ini menerapkan operasi **CRUD (Create, Read, Update, Delete)** secara lengkap dan memanfaatkan fitur **Multi-Threading (`QThread`)** agar antarmuka pengguna (UI) tetap responsif (*tidak freeze*) saat memproses jaringan.

### 👤 Identitas
- **Nama** : Juan Jordan Anugrah
- **NIM** : F1D02310061
- **Kelas** : D

### 🌟 Fitur Utama
1. **Tampilkan Daftar Posts (GET):** Mengambil data secara asinkronus ke dalam bentuk tabel (ID, Title, Author, Status).
2. **Detail Post (GET by ID):** Saat baris diklik, panel di sebelah kanan akan menampilkan rincian post lengkap dengan daftar *comments*.
3. **Tambah Post (POST):** Membuka dialog form untuk menambah post (mencakup proteksi *field* wajib isi). ID kembalian akan dimunculkan dalam *message box*.
4. **Edit Post (PUT):** Mengubah data baris yang dipilih.
5. **Hapus Post (DELETE):** Menghapus data secara *cascade* beserta dialog konfirmasi keamanannya.
6. **Error & State Handling:** Indikator "Loading ⏳" selama proses API, penanganan `Timeout`, `ConnectionError`, serta validasi `422 Unprocessable Entity` jika `slug` tidak unik.

### 🚀 Cara Menjalankan
1. Pastikan Python 3 dan *library* yang diperlukan sudah terpasang.
   ```bash
   pip install PySide6 requests