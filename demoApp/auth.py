import sqlite3

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QWidget

from auth_ui import Ui_AuthPage
from db import BASE_DIR, authenticate_user


class AuthPage(QWidget, Ui_AuthPage):
    auth_success = pyqtSignal(int, int, str)
    guest_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.setWindowTitle("Авторизация")
        self.guest_btn.setProperty("secondary", True)
        pixmap = QPixmap(str(BASE_DIR / "Icon.png"))
        if not pixmap.isNull():
            self.auth_logo_lbl.setPixmap(
                pixmap.scaled(80, 80, Qt.AspectRatioMode.KeepAspectRatio,
                              Qt.TransformationMode.SmoothTransformation)
            )

        self.login_btn.clicked.connect(self.try_auth)
        self.login_le.returnPressed.connect(self.try_auth)
        self.password_le.returnPressed.connect(self.try_auth)
        self.guest_btn.clicked.connect(self.guest_requested.emit)
        self.reset_form()

    def reset_form(self):
        self.login_le.clear()
        self.password_le.clear()
        self._show_error("")
        self.login_le.setFocus()

    def _show_error(self, message):
        self.auth_error_lbl.setText(message)
        self.auth_error_lbl.setVisible(bool(message))

    def try_auth(self):
        login = self.login_le.text().strip()
        password = self.password_le.text()
        if not login or not password:
            self._show_error("Введите логин и пароль.")
            return
        try:
            user = authenticate_user(login, password)
        except sqlite3.Error:
            self._show_error("Не удалось выполнить вход. Проверьте доступность базы данных.")
            return
        if not user:
            self._show_error("Неверный логин или пароль. Проверьте данные и повторите вход.")
            self.password_le.selectAll()
            return
        self._show_error("")
        self.auth_success.emit(user["id"], user["role_id"], user["full_name"])
