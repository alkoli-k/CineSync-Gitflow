"""Экран 0: вход и регистрация."""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QCheckBox, QFrame, QGridLayout, QLabel, QLineEdit,
    QPushButton, QTabWidget, QVBoxLayout, QWidget,
)

from ..config import AVAILABLE_GENRES


class AuthScreen(QWidget):
    login_requested = pyqtSignal(str, str)                 # username, password
    register_requested = pyqtSignal(str, str, list, str)   # username, password, genres, fav_movies

    def __init__(self):
        super().__init__()
        outer = QVBoxLayout(self)
        outer.setAlignment(Qt.AlignmentFlag.AlignCenter)

        card = QFrame()
        card.setObjectName("Card")
        card.setFixedWidth(460)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(24, 24, 24, 24)
        card_layout.setSpacing(14)

        title = QLabel("CineSync")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #d4a33d; background: transparent;")
        subtitle = QLabel("Совместный выбор и просмотр трейлеров")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("color: #9e9ea4; background: transparent;")
        card_layout.addWidget(title)
        card_layout.addWidget(subtitle)

        tabs = QTabWidget()
        tabs.addTab(self._build_login_tab(), "Вход (Sign In)")
        tabs.addTab(self._build_register_tab(), "Регистрация (Sign Up)")
        card_layout.addWidget(tabs)

        self.status_lbl = QLabel("")
        self.status_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_lbl.setStyleSheet("color: #e06c75; background: transparent;")
        card_layout.addWidget(self.status_lbl)

        outer.addWidget(card)

    def _build_login_tab(self) -> QWidget:
        tab = QWidget()
        lay = QVBoxLayout(tab)
        lay.setSpacing(12)
        self.login_user_input = QLineEdit(placeholderText="Логин")
        self.login_pass_input = QLineEdit(placeholderText="Пароль")
        self.login_pass_input.setEchoMode(QLineEdit.EchoMode.Password)
        btn = QPushButton("Войти")
        btn.setObjectName("PrimaryBtn")
        btn.clicked.connect(self._emit_login)
        lay.addWidget(self.login_user_input)
        lay.addWidget(self.login_pass_input)
        lay.addWidget(btn)
        lay.addStretch()
        return tab

    def _build_register_tab(self) -> QWidget:
        tab = QWidget()
        lay = QVBoxLayout(tab)
        lay.setSpacing(10)
        self.reg_user_input = QLineEdit(placeholderText="Придумайте логин")
        self.reg_pass_input = QLineEdit(placeholderText="Придумайте пароль (от 4 символов)")
        self.reg_pass_input.setEchoMode(QLineEdit.EchoMode.Password)

        genres_lbl = QLabel("Ваши любимые жанры:")
        genres_lbl.setStyleSheet("color: #b5b5bb; font-weight: bold; background: transparent;")
        grid = QGridLayout()
        self.reg_genre_checks: list[QCheckBox] = []
        for idx, genre in enumerate(AVAILABLE_GENRES):
            cb = QCheckBox(genre)
            self.reg_genre_checks.append(cb)
            grid.addWidget(cb, idx // 2, idx % 2)

        self.reg_fav_movies_input = QLineEdit(placeholderText="Любимые фильмы (например: Синистер, Начало)")
        btn = QPushButton("Зарегистрироваться")
        btn.setObjectName("PrimaryBtn")
        btn.clicked.connect(self._emit_register)

        lay.addWidget(self.reg_user_input)
        lay.addWidget(self.reg_pass_input)
        lay.addWidget(genres_lbl)
        lay.addLayout(grid)
        lay.addWidget(self.reg_fav_movies_input)
        lay.addWidget(btn)
        return tab

    def _emit_login(self):
        self.status_lbl.setText("")
        self.login_requested.emit(self.login_user_input.text(), self.login_pass_input.text())

    def _emit_register(self):
        self.status_lbl.setText("")
        genres = [cb.text() for cb in self.reg_genre_checks if cb.isChecked()]
        self.register_requested.emit(
            self.reg_user_input.text(),
            self.reg_pass_input.text(),
            genres,
            self.reg_fav_movies_input.text(),
        )

    def set_status(self, text: str):
        self.status_lbl.setText(text)
