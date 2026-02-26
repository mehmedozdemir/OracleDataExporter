from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QApplication
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from app.core.db_manager import DBManager


class ConnectionDialog(QDialog):
    """Dialog for adding or editing Oracle database connections."""

    def __init__(self, parent=None, connection_name="", connection_details=None):
        super().__init__(parent)
        self.setWindowTitle("Bağlantı Düzenle" if connection_name else "Yeni Bağlantı Ekle")
        self.setMinimumWidth(420)
        self.setModal(True)
        self.setStyleSheet(self._get_stylesheet())

        self._result_data = None  # Will hold (name, details) on accept

        self._init_ui()

        # Pre-fill if editing
        if connection_name and connection_details:
            self.inp_name.setText(connection_name)
            self.inp_host.setText(connection_details.get("host", ""))
            self.inp_port.setText(connection_details.get("port", ""))
            self.inp_service.setText(connection_details.get("service", ""))
            self.inp_user.setText(connection_details.get("user", ""))
            self.inp_pass.setText(connection_details.get("password", ""))

    def _get_stylesheet(self):
        return """
        QDialog {
            background-color: #1e1e2e;
            color: #cdd6f4;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }
        QLabel {
            color: #bac2de;
            font-weight: bold;
            margin-top: 4px;
        }
        QLineEdit {
            background-color: #313244;
            color: #cdd6f4;
            border: 1px solid #45475a;
            border-radius: 4px;
            padding: 8px;
            font-size: 10pt;
        }
        QLineEdit:focus {
            border: 1px solid #89b4fa;
        }
        QPushButton {
            background-color: #89b4fa;
            color: #11111b;
            border: none;
            border-radius: 4px;
            padding: 10px 20px;
            font-weight: bold;
            font-size: 10pt;
        }
        QPushButton:hover { background-color: #b4befe; }
        QPushButton:pressed { background-color: #74c7ec; }
        QPushButton:disabled { background-color: #45475a; color: #6c7086; }

        QPushButton#test_btn {
            background-color: #fab387;
            color: #11111b;
        }
        QPushButton#test_btn:hover { background-color: #f9e2af; }

        QPushButton#cancel_dialog_btn {
            background-color: #585b70;
            color: #cdd6f4;
        }
        QPushButton#cancel_dialog_btn:hover { background-color: #6c7086; }
        """

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(6)
        layout.setContentsMargins(20, 20, 20, 20)

        # --- Form Fields ---
        fields = [
            ("Bağlantı Adı", "Bağlantı Adı"),
            ("Host", "ör: localhost veya hostname"),
            ("Port", "ör: 1521"),
            ("Service Name / SID", "Service Name veya SID"),
            ("Kullanıcı Adı", "Kullanıcı Adı"),
            ("Şifre", "Şifre"),
        ]

        self.inp_name = QLineEdit()
        self.inp_name.setPlaceholderText(fields[0][1])
        self.inp_host = QLineEdit()
        self.inp_host.setPlaceholderText(fields[1][1])
        self.inp_port = QLineEdit()
        self.inp_port.setPlaceholderText(fields[2][1])
        self.inp_service = QLineEdit()
        self.inp_service.setPlaceholderText(fields[3][1])
        self.inp_user = QLineEdit()
        self.inp_user.setPlaceholderText(fields[4][1])
        self.inp_pass = QLineEdit()
        self.inp_pass.setPlaceholderText(fields[5][1])
        self.inp_pass.setEchoMode(QLineEdit.EchoMode.Password)

        inputs = [
            (fields[0][0], self.inp_name),
            (fields[1][0], self.inp_host),
            (fields[2][0], self.inp_port),
            (fields[3][0], self.inp_service),
            (fields[4][0], self.inp_user),
            (fields[5][0], self.inp_pass),
        ]

        for label_text, inp_widget in inputs:
            lbl = QLabel(label_text)
            layout.addWidget(lbl)
            layout.addWidget(inp_widget)

        layout.addSpacing(12)

        # --- Button Row ---
        btn_layout = QHBoxLayout()

        self.btn_test = QPushButton("🔌 Test Et")
        self.btn_test.setObjectName("test_btn")
        self.btn_test.clicked.connect(self._test_connection)

        self.btn_save = QPushButton("💾 Kaydet")
        self.btn_save.clicked.connect(self._save)

        self.btn_cancel = QPushButton("İptal")
        self.btn_cancel.setObjectName("cancel_dialog_btn")
        self.btn_cancel.clicked.connect(self.reject)

        btn_layout.addWidget(self.btn_test)
        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_cancel)
        btn_layout.addWidget(self.btn_save)

        layout.addLayout(btn_layout)

    def _test_connection(self):
        host = self.inp_host.text().strip()
        port = self.inp_port.text().strip()
        service = self.inp_service.text().strip()
        user = self.inp_user.text().strip()
        password = self.inp_pass.text().strip()

        if not all([host, port, service, user, password]):
            QMessageBox.warning(self, "Eksik Bilgi", "Lütfen tüm bağlantı bilgilerini doldurun.")
            return

        self.btn_test.setEnabled(False)
        self.btn_test.setText("Test Ediliyor...")
        QApplication.processEvents()

        success, message = DBManager.test_connection(host, port, service, user, password)

        self.btn_test.setEnabled(True)
        self.btn_test.setText("🔌 Test Et")

        if success:
            QMessageBox.information(self, "Bağlantı Başarılı", message)
        else:
            QMessageBox.critical(self, "Bağlantı Hatası", message)

    def _save(self):
        name = self.inp_name.text().strip()
        if not name:
            QMessageBox.warning(self, "Uyarı", "Bağlantı Adı boş olamaz.")
            return

        self._result_data = (name, {
            "host": self.inp_host.text().strip(),
            "port": self.inp_port.text().strip(),
            "service": self.inp_service.text().strip(),
            "user": self.inp_user.text().strip(),
            "password": self.inp_pass.text().strip(),
        })
        self.accept()

    def get_result(self):
        """Returns (name, details_dict) if saved, or None if cancelled."""
        return self._result_data
