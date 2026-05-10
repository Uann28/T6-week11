# Nama  : Juan Jordan Anugrah
# NIM   : F1D02310061
# Kelas : D
# Tugas : Tugas 5 — Threading & REST API

import sys
import requests
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                               QHBoxLayout, QLabel, QPushButton, QTableWidget, 
                               QTableWidgetItem, QMessageBox, QHeaderView,
                               QLineEdit, QComboBox, QDialog, QFormLayout, QTextEdit,
                               QListWidget)
from PySide6.QtCore import Qt, QThread, Signal

BASE_URL = "https://api.pahrul.my.id/api/posts"

class ApiWorker(QThread):
    success = Signal(str, object)
    error = Signal(str)

    def __init__(self, action_type, method, url, data=None):
        super().__init__()
        self.action_type = action_type
        self.method = method
        self.url = url
        self.data = data

    def run(self):
        try:
            if self.method == 'GET':
                response = requests.get(self.url, timeout=10)
            elif self.method == 'POST':
                response = requests.post(self.url, json=self.data, timeout=10)
            elif self.method == 'PUT':
                response = requests.put(self.url, json=self.data, timeout=10)
            elif self.method == 'DELETE':
                response = requests.delete(self.url, timeout=10)

            if response.status_code in [200, 201]:
                res_data = response.json() if response.text else {}
                self.success.emit(self.action_type, res_data)
            elif response.status_code == 422:
                err_msg = response.json().get('message', 'Validasi Gagal (422)')
                self.error.emit(f"Error 422: {err_msg}")
            elif response.status_code == 404:
                self.error.emit("Error 404: Data tidak ditemukan.")
            else:
                self.error.emit(f"Error {response.status_code}: Gagal memproses permintaan.")
                
        except requests.exceptions.Timeout:
            self.error.emit("Timeout Error: Server tidak merespon dalam 10 detik.")
        except requests.exceptions.ConnectionError:
            self.error.emit("Connection Error: Gagal terhubung ke server. Periksa koneksi internet Anda.")
        except Exception as e:
            self.error.emit(f"Terjadi kesalahan: {str(e)}")

class PostDialog(QDialog):
    def __init__(self, parent=None, data_edit=None):
        super().__init__(parent)
        self.setWindowTitle("Tambah Post Baru" if not data_edit else "Edit Post")
        self.resize(400, 400)

        layout = QVBoxLayout(self)
        form_layout = QFormLayout()

        self.in_title = QLineEdit()
        self.in_body = QTextEdit()
        self.in_author = QLineEdit()
        self.in_slug = QLineEdit()
        self.in_status = QComboBox()
        self.in_status.addItems(["published", "draft"])

        form_layout.addRow("Title *", self.in_title)
        form_layout.addRow("Author *", self.in_author)
        form_layout.addRow("Slug *", self.in_slug)
        form_layout.addRow("Status", self.in_status)
        form_layout.addRow("Body *", self.in_body)
        layout.addLayout(form_layout)

        btn_layout = QHBoxLayout()
        self.btn_save = QPushButton("Simpan")
        self.btn_cancel = QPushButton("Batal")
        btn_layout.addWidget(self.btn_save)
        btn_layout.addWidget(self.btn_cancel)
        layout.addLayout(btn_layout)

        self.btn_save.clicked.connect(self.validate_and_accept)
        self.btn_cancel.clicked.connect(self.reject)

        if data_edit:
            self.in_title.setText(data_edit.get('title', ''))
            self.in_body.setText(data_edit.get('body', ''))
            self.in_author.setText(data_edit.get('author', ''))
            self.in_slug.setText(data_edit.get('slug', ''))
            self.in_status.setCurrentText(data_edit.get('status', 'draft'))

    def validate_and_accept(self):
        if not self.in_title.text() or not self.in_author.text() or not self.in_slug.text() or not self.in_body.toPlainText():
            QMessageBox.warning(self, "Peringatan", "Semua field yang ditandai bintang (*) wajib diisi!")
            return
        self.accept()

    def get_data(self):
        return {
            "title": self.in_title.text().strip(),
            "body": self.in_body.toPlainText().strip(),
            "author": self.in_author.text().strip(),
            "slug": self.in_slug.text().strip(),
            "status": self.in_status.currentText()
        }

class PostManagerApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Post Manager - Tugas 5 REST API")
        self.resize(900, 600)

        self.setup_ui()
        self.fetch_posts()

    def setup_ui(self):
        main_widget = QWidget()
        main_layout = QHBoxLayout(main_widget)

        left_panel = QVBoxLayout()
        
        self.lbl_status = QLabel("Status: Idle")
        self.lbl_status.setStyleSheet("font-weight: bold; color: blue;")
        left_panel.addWidget(self.lbl_status)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["ID", "Title", "Author", "Status"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        left_panel.addWidget(self.table)

        btn_layout = QHBoxLayout()
        self.btn_refresh = QPushButton("🔄 Refresh")
        self.btn_add = QPushButton("➕ Tambah Post")
        self.btn_edit = QPushButton("✏️ Edit Post")
        self.btn_delete = QPushButton("🗑️ Hapus Post")
        
        self.btn_edit.setEnabled(False)
        self.btn_delete.setEnabled(False)

        btn_layout.addWidget(self.btn_refresh)
        btn_layout.addWidget(self.btn_add)
        btn_layout.addWidget(self.btn_edit)
        btn_layout.addWidget(self.btn_delete)
        left_panel.addLayout(btn_layout)

        right_panel = QVBoxLayout()
        right_panel.addWidget(QLabel("<b>Detail Post & Comments</b>"))
        
        self.detail_info = QTextEdit()
        self.detail_info.setReadOnly(True)
        self.detail_info.setPlaceholderText("Pilih post di tabel untuk melihat detail...")
        right_panel.addWidget(self.detail_info, 1)

        self.list_comments = QListWidget()
        right_panel.addWidget(QLabel("<b>Komentar:</b>"))
        right_panel.addWidget(self.list_comments, 1)

        main_layout.addLayout(left_panel, 2)
        main_layout.addLayout(right_panel, 1)
        self.setCentralWidget(main_widget)

        self.btn_refresh.clicked.connect(self.fetch_posts)
        self.btn_add.clicked.connect(self.action_add)
        self.btn_edit.clicked.connect(self.action_edit)
        self.btn_delete.clicked.connect(self.action_delete)
        self.table.itemSelectionChanged.connect(self.on_table_select)

    def set_loading(self, is_loading, text="Loading..."):
        if is_loading:
            self.lbl_status.setText(f"Status: {text} ⏳")
            self.btn_refresh.setEnabled(False)
            self.btn_add.setEnabled(False)
            self.table.setEnabled(False)
        else:
            self.lbl_status.setText("Status: Selesai ✅")
            self.btn_refresh.setEnabled(True)
            self.btn_add.setEnabled(True)
            self.table.setEnabled(True)

    def on_table_select(self):
        has_selection = len(self.table.selectedItems()) > 0
        self.btn_edit.setEnabled(has_selection)
        self.btn_delete.setEnabled(has_selection)
        
        if has_selection:
            post_id = self.table.item(self.table.currentRow(), 0).text()
            self.fetch_detail(post_id)

    def fetch_posts(self):
        self.set_loading(True, "Mengambil data posts...")
        self.worker = ApiWorker('FETCH_ALL', 'GET', BASE_URL)
        self.worker.success.connect(self.handle_success)
        self.worker.error.connect(self.handle_error)
        self.worker.start()

    def fetch_detail(self, post_id):
        self.set_loading(True, f"Mengambil detail post {post_id}...")
        url = f"{BASE_URL}/{post_id}"
        self.worker = ApiWorker('FETCH_DETAIL', 'GET', url)
        self.worker.success.connect(self.handle_success)
        self.worker.error.connect(self.handle_error)
        self.worker.start()

    def action_add(self):
        dialog = PostDialog(self)
        if dialog.exec():
            data = dialog.get_data()
            self.set_loading(True, "Menyimpan post baru...")
            self.worker = ApiWorker('CREATE', 'POST', BASE_URL, data)
            self.worker.success.connect(self.handle_success)
            self.worker.error.connect(self.handle_error)
            self.worker.start()

    def action_edit(self):
        row = self.table.currentRow()
        if row < 0: return
        
        post_id = self.table.item(row, 0).text()
        title = self.table.item(row, 1).text()
        author = self.table.item(row, 2).text()
        status = self.table.item(row, 3).text()
        
        data_lama = {
            "title": title, "author": author, "status": status,
            "body": "Isi post...", "slug": title.lower().replace(" ", "-")
        }

        dialog = PostDialog(self, data_edit=data_lama)
        if dialog.exec():
            new_data = dialog.get_data()
            url = f"{BASE_URL}/{post_id}"
            self.set_loading(True, f"Memperbarui post {post_id}...")
            self.worker = ApiWorker('UPDATE', 'PUT', url, new_data)
            self.worker.success.connect(self.handle_success)
            self.worker.error.connect(self.handle_error)
            self.worker.start()

    def action_delete(self):
        row = self.table.currentRow()
        if row < 0: return
        
        post_id = self.table.item(row, 0).text()
        title = self.table.item(row, 1).text()
        
        konfirmasi = QMessageBox.question(self, "Konfirmasi Hapus", 
                                          f"Yakin ingin menghapus Post '{title}'? \nSemua comments akan ikut terhapus (Cascade).",
                                          QMessageBox.Yes | QMessageBox.No)
        if konfirmasi == QMessageBox.Yes:
            url = f"{BASE_URL}/{post_id}"
            self.set_loading(True, f"Menghapus post {post_id}...")
            self.worker = ApiWorker('DELETE', 'DELETE', url)
            self.worker.success.connect(self.handle_success)
            self.worker.error.connect(self.handle_error)
            self.worker.start()

    def handle_success(self, action_type, data):
        self.set_loading(False)
        
        real_data = data.get('data', data) if isinstance(data, dict) else data

        if action_type == 'FETCH_ALL':
            self.table.setRowCount(0)
            if isinstance(real_data, list):
                for row_idx, post in enumerate(real_data):
                    self.table.insertRow(row_idx)
                    self.table.setItem(row_idx, 0, QTableWidgetItem(str(post.get('id', ''))))
                    self.table.setItem(row_idx, 1, QTableWidgetItem(str(post.get('title', ''))))
                    self.table.setItem(row_idx, 2, QTableWidgetItem(str(post.get('author', ''))))
                    self.table.setItem(row_idx, 3, QTableWidgetItem(str(post.get('status', ''))))

        elif action_type == 'FETCH_DETAIL':
            post = real_data
            info = (f"ID: {post.get('id')}\n"
                    f"Title: {post.get('title')}\n"
                    f"Author: {post.get('author')}\n"
                    f"Slug: {post.get('slug')}\n"
                    f"Status: {post.get('status')}\n\n"
                    f"Body:\n{post.get('body')}")
            self.detail_info.setText(info)
            
            self.list_comments.clear()
            comments = post.get('comments', [])
            if comments:
                for c in comments:
                    self.list_comments.addItem(f"- {c.get('body')} (by {c.get('author', 'Anon')})")
            else:
                self.list_comments.addItem("Belum ada komentar.")

        elif action_type == 'CREATE':
            post_id = real_data.get('id', 'Unknown')
            QMessageBox.information(self, "Sukses", f"Post berhasil dibuat! (ID: {post_id})")
            self.fetch_posts()

        elif action_type == 'UPDATE':
            QMessageBox.information(self, "Sukses", "Post berhasil diperbarui!")
            self.fetch_posts()
            self.detail_info.clear()
            self.list_comments.clear()

        elif action_type == 'DELETE':
            QMessageBox.information(self, "Sukses", "Post beserta komentarnya berhasil dihapus!")
            self.fetch_posts()
            self.detail_info.clear()
            self.list_comments.clear()

    def handle_error(self, err_msg):
        self.set_loading(False)
        QMessageBox.critical(self, "Error API", err_msg)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = PostManagerApp()
    window.show()
    sys.exit(app.exec())