from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QSplitter, QGroupBox, QListWidget, QPushButton,
    QLabel, QLineEdit, QTextEdit, QComboBox, QFileDialog, QProgressBar,
    QMessageBox
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont
import os

from app.utils.settings import SettingsManager
from app.core.db_manager import DBManager
from app.core.export_worker import ExportWorker
from app.ui.connection_dialog import ConnectionDialog

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Oracle Data Exporter")
        self.resize(1000, 700)
        self.setStyleSheet(self._get_dark_stylesheet())
        
        self.settings = SettingsManager()
        self.export_worker = None
        
        self.init_ui()
        self.load_connections()
        
    def _get_dark_stylesheet(self):
        return """
        QMainWindow { background-color: #1e1e2e; color: #cdd6f4; }
        QWidget { background-color: #1e1e2e; color: #cdd6f4; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }
        
        QGroupBox {
            border: 1px solid #45475a;
            border-radius: 6px;
            margin-top: 10px;
            padding-top: 15px;
            color: #bac2de;
            font-weight: bold;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            subcontrol-position: top left;
            padding: 0 5px;
            color: #89b4fa;
        }
        
        QPushButton {
            background-color: #89b4fa;
            color: #11111b;
            border: none;
            border-radius: 4px;
            padding: 8px 16px;
            font-weight: bold;
        }
        QPushButton:hover { background-color: #b4befe; }
        QPushButton:pressed { background-color: #74c7ec; }
        QPushButton:disabled { background-color: #45475a; color: #6c7086; }
        
        QPushButton#new_op_btn {
            background-color: #a6e3a1;
            color: #11111b;
        }
        QPushButton#new_op_btn:hover { background-color: #94e2d5; }
        QPushButton#new_op_btn:disabled { background-color: #45475a; color: #6c7086; }
        
        QPushButton#cancel_btn {
            background-color: #f38ba8;
            color: #11111b;
        }
        QPushButton#cancel_btn:hover { background-color: #eba0ac; }
        
        QLineEdit, QTextEdit, QComboBox, QListWidget {
            background-color: #313244;
            color: #cdd6f4;
            border: 1px solid #45475a;
            border-radius: 4px;
            padding: 6px;
        }
        QLineEdit:focus, QTextEdit:focus, QComboBox:focus, QListWidget:focus {
            border: 1px solid #89b4fa;
        }
        
        QProgressBar {
            background-color: #313244;
            border: 1px solid #45475a;
            border-radius: 4px;
            text-align: center;
            color: white;
            font-weight: bold;
        }
        QProgressBar::chunk {
            background-color: #a6e3a1;
            border-radius: 3px;
        }
        """

    def init_ui(self):
        # Central widget and main layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        
        # Splitter to divide left panel (Connections) and right panel (Query & Export)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        main_layout.addWidget(splitter)
        
        # --- Left Panel ---
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        
        # Connections Group
        conn_group = QGroupBox("Bağlantılar (Connections)")
        conn_layout = QVBoxLayout()
        
        self.conn_list = QListWidget()
        conn_layout.addWidget(self.conn_list)
        
        btn_layout = QHBoxLayout()
        btn_add = QPushButton("➕ Ekle")
        btn_edit = QPushButton("✏️ Düzenle")
        btn_del = QPushButton("🗑️ Sil")
        
        btn_add.clicked.connect(self.add_connection)
        btn_edit.clicked.connect(self.edit_connection)
        btn_del.clicked.connect(self.delete_connection)
        self.conn_list.itemDoubleClicked.connect(self.edit_connection)
        
        btn_layout.addWidget(btn_add)
        btn_layout.addWidget(btn_edit)
        btn_layout.addWidget(btn_del)
        conn_layout.addLayout(btn_layout)
        
        conn_group.setLayout(conn_layout)
        left_layout.addWidget(conn_group)
        
        # --- Right Panel ---
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        
        # Query Group
        query_group = QGroupBox("SQL Sorgusu")
        query_layout = QVBoxLayout()
        self.query_editor = QTextEdit()
        self.query_editor.setPlaceholderText("SELECT * FROM ...")
        self.query_editor.setFont(QFont("Consolas", 11))
        query_layout.addWidget(self.query_editor)
        query_group.setLayout(query_layout)
        
        # Export Settings Group
        export_group = QGroupBox("Dışa Aktarım Ayarları")
        export_layout = QVBoxLayout()
        
        # File selector
        file_layout = QHBoxLayout()
        self.inp_file_path = QLineEdit()
        self.inp_file_path.setPlaceholderText("Hedef dosya yolu...")
        self.inp_file_path.setReadOnly(True)
        btn_browse = QPushButton("Gözat")
        btn_browse.clicked.connect(self.browse_file)
        
        file_layout.addWidget(self.inp_file_path)
        file_layout.addWidget(btn_browse)
        
        # Options
        options_layout = QHBoxLayout()
        
        self.combo_format = QComboBox()
        self.combo_format.addItems(["Excel (.xlsx)", "CSV (.csv)"])
        
        self.combo_chunk = QComboBox()
        self.combo_chunk.addItems(["Chunk: 10,000", "Chunk: 50,000", "Chunk: 100,000", "Chunk: 250,000"])
        self.combo_chunk.setCurrentIndex(1) # Default 50k
        
        options_layout.addWidget(QLabel("Format:"))
        options_layout.addWidget(self.combo_format)
        options_layout.addWidget(QLabel("Okuma Boyutu (Satır):"))
        options_layout.addWidget(self.combo_chunk)
        options_layout.addStretch()
        
        export_layout.addLayout(file_layout)
        export_layout.addLayout(options_layout)
        export_group.setLayout(export_layout)
        
        # Status Group
        status_group = QGroupBox("İşlem Durumu")
        status_layout = QVBoxLayout()
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFormat("Bekliyor...")
        
        self.lbl_stats = QLabel("İşlenen Satır: 0 | Hız: 0 satır/sn | Geçen Süre: 00:00")
        
        actions_layout = QHBoxLayout()
        self.btn_export = QPushButton("▶ Dışa Aktar (Başlat)")
        self.btn_export.clicked.connect(self.start_export)
        
        self.btn_cancel = QPushButton("■ İptal Et")
        self.btn_cancel.setObjectName("cancel_btn")
        self.btn_cancel.setEnabled(False)
        self.btn_cancel.clicked.connect(self.cancel_export)
        
        self.btn_new_op = QPushButton("🔄 Yeni İşlem")
        self.btn_new_op.setObjectName("new_op_btn")
        self.btn_new_op.setEnabled(False)
        self.btn_new_op.clicked.connect(self.reset_for_new_operation)
        
        actions_layout.addWidget(self.btn_export)
        actions_layout.addWidget(self.btn_cancel)
        actions_layout.addWidget(self.btn_new_op)
        
        status_layout.addWidget(self.progress_bar)
        status_layout.addWidget(self.lbl_stats)
        status_layout.addLayout(actions_layout)
        status_group.setLayout(status_layout)
        
        right_layout.addWidget(query_group, stretch=2)
        right_layout.addWidget(export_group)
        right_layout.addWidget(status_group)
        
        # Add to splitter
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([250, 750]) # Initial widths

    def browse_file(self):
        file_format = self.combo_format.currentText()
        if "Excel" in file_format:
            filter_str = "Excel Files (*.xlsx)"
            default_ext = ".xlsx"
        else:
            filter_str = "CSV Files (*.csv)"
            default_ext = ".csv"
            
        path, _ = QFileDialog.getSaveFileName(self, "Kaydedilecek Dosyayı Seç", "", filter_str)
        if path:
            if not path.endswith(default_ext):
                path += default_ext
            self.inp_file_path.setText(path)

    def load_connections(self):
        self.conn_list.clear()
        for name in self.settings.connections.keys():
            self.conn_list.addItem(name)
            
    def add_connection(self):
        """Opens an empty dialog to add a new connection."""
        dialog = ConnectionDialog(self)
        if dialog.exec() == ConnectionDialog.DialogCode.Accepted:
            result = dialog.get_result()
            if result:
                name, details = result
                self.settings.add_connection(name, details)
                self.load_connections()
                QMessageBox.information(self, "Bilgi", f"'{name}' bağlantısı kaydedildi.")

    def edit_connection(self):
        """Opens a pre-filled dialog to edit the selected connection."""
        item = self.conn_list.currentItem()
        if not item:
            QMessageBox.warning(self, "Uyarı", "Lütfen düzenlemek istediğiniz bağlantıyı seçin.")
            return

        name = item.text()
        details = self.settings.get_connection(name)
        if not details:
            return

        dialog = ConnectionDialog(self, connection_name=name, connection_details=details)
        if dialog.exec() == ConnectionDialog.DialogCode.Accepted:
            result = dialog.get_result()
            if result:
                new_name, new_details = result
                # If name changed, delete old one
                if new_name != name:
                    self.settings.delete_connection(name)
                self.settings.add_connection(new_name, new_details)
                self.load_connections()
                QMessageBox.information(self, "Bilgi", f"'{new_name}' bağlantısı güncellendi.")

    def delete_connection(self):
        item = self.conn_list.currentItem()
        if not item:
            return
            
        name = item.text()
        reply = QMessageBox.question(self, "Emin misiniz?", f"'{name}' silinecek. Onaylıyor musunuz?",
                                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            self.settings.delete_connection(name)
            self.load_connections()

    def start_export(self):
        # 1. Validate form inputs
        item = self.conn_list.currentItem()
        if not item:
            QMessageBox.warning(self, "Uyarı", "Lütfen sol panelden bir bağlantı (Connection) seçin.")
            return
            
        db_details = self.settings.get_connection(item.text())
        query = self.query_editor.toPlainText().strip()
        if not query:
            QMessageBox.warning(self, "Uyarı", "Lütfen dışa aktarılacak SQL sorgusunu yazın.")
            return
            
        file_path = self.inp_file_path.text().strip()
        if not file_path:
            QMessageBox.warning(self, "Uyarı", "Lütfen hedef dosya yolunu seçin.")
            return
            
        # 2. Extract settings
        file_format = self.combo_format.currentText()
        
        chunk_str = self.combo_chunk.currentText()
        chunk_size = int(chunk_str.split(":")[1].replace(",", "").strip())
        
        # 3. Setup UI for processing
        self.btn_export.setEnabled(False)
        self.btn_cancel.setEnabled(True)
        self.query_editor.setReadOnly(True)
        self.progress_bar.setFormat("İşlem Başladı...")
        
        # 4. Create and start worker
        self.export_worker = ExportWorker(db_details, query, file_path, file_format, chunk_size)
        self.export_worker.progress.connect(self.on_export_progress)
        self.export_worker.status.connect(self.on_export_status)
        self.export_worker.finished.connect(self.on_export_finished)
        self.export_worker.start()

    def cancel_export(self):
        if self.export_worker and self.export_worker.isRunning():
            self.export_worker.cancel()
            self.btn_cancel.setEnabled(False)
            self.btn_cancel.setText("İptal Ediliyor...")
            self.progress_bar.setFormat("İptal Ediliyor...")

    def on_export_progress(self, rows_processed):
        # Since max is unknown, we just make it a busy indicator visually or just keep it solid
        self.progress_bar.setMaximum(0) # Makes it pulse if we want, or we can just leave it 100%
        self.progress_bar.setFormat(f"İşleniyor: {rows_processed:,} satır")
        
    def on_export_status(self, msg):
        self.lbl_stats.setText(msg)

    def on_export_finished(self, success, message):
        self.btn_export.setEnabled(True)
        self.btn_cancel.setEnabled(False)
        self.btn_cancel.setText("■ İptal Et")
        self.query_editor.setReadOnly(False)
        self.progress_bar.setMaximum(100) # Stop busy indicator
        self.progress_bar.setValue(100 if success else 0)
        self.btn_new_op.setEnabled(True)
        
        if success:
            self.progress_bar.setFormat("Tamamlandı!")
            self._show_success_dialog(message)
        else:
            self.progress_bar.setFormat("Hata / İptal")
            QMessageBox.warning(self, "Dışa Aktarım Durdu", message)

    def _show_success_dialog(self, message):
        """Shows a custom dialog with 'Open File' and 'New Operation' options."""
        dialog = QMessageBox(self)
        dialog.setWindowTitle("Dışa Aktarım Tamamlandı")
        dialog.setText(message)
        dialog.setIcon(QMessageBox.Icon.Information)
        
        btn_open = dialog.addButton("📂 Dosyayı Aç", QMessageBox.ButtonRole.AcceptRole)
        btn_new = dialog.addButton("🔄 Yeni İşlem Başlat", QMessageBox.ButtonRole.ActionRole)
        btn_close = dialog.addButton("Kapat", QMessageBox.ButtonRole.RejectRole)
        
        dialog.exec()
        
        clicked = dialog.clickedButton()
        if clicked == btn_open:
            file_path = self.inp_file_path.text().strip()
            if file_path and os.path.exists(file_path):
                os.startfile(file_path)
        elif clicked == btn_new:
            self.reset_for_new_operation()

    def reset_for_new_operation(self):
        """Resets the UI to be ready for a brand new export operation."""
        # Clear query
        self.query_editor.clear()
        
        # Clear file path
        self.inp_file_path.clear()
        
        # Reset progress bar
        self.progress_bar.setValue(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setFormat("Bekliyor...")
        
        # Reset stats label
        self.lbl_stats.setText("İşlenen Satır: 0 | Hız: 0 satır/sn | Geçen Süre: 00:00")
        
        # Reset combo boxes to defaults
        self.combo_format.setCurrentIndex(0)
        self.combo_chunk.setCurrentIndex(1)  # Default 50k
        
        # Reset buttons state
        self.btn_export.setEnabled(True)
        self.btn_cancel.setEnabled(False)
        self.btn_cancel.setText("■ İptal Et")
        self.btn_new_op.setEnabled(False)
        
        # Clear worker reference
        self.export_worker = None

# We need QApplication to be imported to use QApplication.processEvents()
from PyQt6.QtWidgets import QApplication
