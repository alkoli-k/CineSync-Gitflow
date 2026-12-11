"""Экран 1: лобби — подключение к комнате и выбор жанров."""

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (
    QCheckBox, QFrame, QGridLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QVBoxLayout, QWidget,
)

from ..config import AVAILABLE_GENRES


class LobbyScreen(QWidget):
    join_room_requested = pyqtSignal(str)       # room code
    submit_prefs_requested = pyqtSignal(list)   # genres
    start_requested = pyqtSignal(list)          # genres

    def __init__(self):
        super().__init__()
        main = QVBoxLayout(self)
        main.setContentsMargins(24, 20, 24, 20)
        main.setSpacing(16)

        header = QHBoxLayout()
        self.profile_lbl = QLabel("Профиль")
        self.profile_lbl.setStyleSheet("font-size: 16px; font-weight: bold; color: #d4a33d;")
        header.addWidget(self.profile_lbl)
        header.addStretch()
        main.addLayout(header)

        body = QHBoxLayout()
        body.setSpacing(18)
        body.addWidget(self._build_left_card())
        body.addWidget(self._build_right_card(), stretch=1)
        main.addLayout(body)

    def _build_left_card(self) -> QFrame:
        card = QFrame()
        card.setObjectName("Card")
        card.setFixedWidth(320)
        lay = QVBoxLayout(card)
        lay.setContentsMargins(18, 18, 18, 18)
        lay.setSpacing(12)

        step_lbl = QLabel("1. Подключение к комнате")
        step_lbl.setStyleSheet("font-weight: bold; font-size: 15px; background: transparent;")
        lay.addWidget(step_lbl)

        self.room_input = QLineEdit(placeholderText="Код комнаты (например: 123)")
        self.join_room_btn = QPushButton("Войти в комнату")
        self.join_room_btn.clicked.connect(self._emit_join)

        self.members_lbl = QLabel("Участники комнаты:\n— пока не подключены —")
        self.members_lbl.setWordWrap(True)
        self.members_lbl.setStyleSheet("color: #b5b5bb; background: transparent; padding-top: 8px;")

        lay.addWidget(self.room_input)
        lay.addWidget(self.join_room_btn)
        lay.addWidget(self.members_lbl)
        lay.addStretch()
        return card

    def _build_right_card(self) -> QFrame:
        card = QFrame()
        card.setObjectName("Card")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(20, 18, 20, 18)
        lay.setSpacing(14)

        step_lbl = QLabel("2. Выберите жанры на вечер")
        step_lbl.setStyleSheet("font-weight: bold; font-size: 15px; background: transparent;")
        hint_lbl = QLabel("Если ничего не отмечать, сервер автоматически возьмет любимые жанры из ваших профилей.")
        hint_lbl.setWordWrap(True)
        hint_lbl.setStyleSheet("color: #9e9ea4; background: transparent;")
        lay.addWidget(step_lbl)
        lay.addWidget(hint_lbl)

        grid = QGridLayout()
        grid.setVerticalSpacing(14)
        grid.setHorizontalSpacing(20)
        self.genre_checks: list[QCheckBox] = []
        for idx, genre in enumerate(AVAILABLE_GENRES):
            cb = QCheckBox(genre)
            cb.setStyleSheet("font-size: 15px; background: transparent;")
            self.genre_checks.append(cb)
            grid.addWidget(cb, idx // 2, idx % 2)
        lay.addLayout(grid)
        lay.addStretch()

        row = QHBoxLayout()
        self.ready_btn = QPushButton("Подтвердить жанры (Готов)")
        self.ready_btn.setEnabled(False)
        self.ready_btn.clicked.connect(lambda: self.submit_prefs_requested.emit(self.selected_genres()))

        self.start_btn = QPushButton("Начать выбор фильмов")
        self.start_btn.setObjectName("PrimaryBtn")
        self.start_btn.setEnabled(False)
        self.start_btn.clicked.connect(lambda: self.start_requested.emit(self.selected_genres()))

        row.addWidget(self.ready_btn)
        row.addWidget(self.start_btn)
        lay.addLayout(row)

        self.status_lbl = QLabel("")
        self.status_lbl.setStyleSheet("color: #d4a33d; background: transparent;")
        lay.addWidget(self.status_lbl)
        return card

    # ---- публичный интерфейс ----
    def selected_genres(self) -> list[str]:
        return [cb.text() for cb in self.genre_checks if cb.isChecked()]

    def set_profile(self, username: str, fav_genres: list[str]):
        favs = ", ".join(fav_genres) or "не выбраны"
        self.profile_lbl.setText(f"Пользователь: {username}  |  Любимые жанры: {favs}")
        for cb in self.genre_checks:
            cb.setChecked(cb.text() in fav_genres)

    def set_members(self, room: str, members: list[dict]):
        lines = [f"Участники комнаты {room}:"]
        for m in members:
            mark = "Готов" if m["ready"] else "выбирает..."
            note = f" ({', '.join(m['genres'])})" if m.get("genres") else ""
            lines.append(f"• {m['username']} — {mark}{note}")
        self.members_lbl.setText("\n".join(lines))

    def set_actions_enabled(self, enabled: bool):
        self.ready_btn.setEnabled(enabled)
        self.start_btn.setEnabled(enabled)

    def set_status(self, text: str):
        self.status_lbl.setText(text)

    def _emit_join(self):
        room = self.room_input.text().strip()
        if room:
            self.join_room_requested.emit(room)
