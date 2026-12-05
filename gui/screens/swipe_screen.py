"""Экран 2: карточка фильма, описание и отзывы."""

import aiohttp
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QVBoxLayout, QWidget,
)

REVIEW_COLORS = {"POSITIVE": "#4caf50", "NEGATIVE": "#e06c75"}
REVIEW_COLOR_DEFAULT = "#8e8e93"


class SwipeScreen(QWidget):
    vote_requested = pyqtSignal(str)   # "like" / "skip"
    history_requested = pyqtSignal()
    lobby_requested = pyqtSignal()

    def __init__(self):
        super().__init__()
        main = QVBoxLayout(self)
        main.setContentsMargins(20, 16, 20, 16)
        main.setSpacing(12)

        main.addLayout(self._build_top_bar())

        content = QHBoxLayout()
        content.setSpacing(20)
        content.addLayout(self._build_left_column())
        content.addWidget(self._build_info_card(), stretch=1)
        main.addLayout(content)

    def _build_top_bar(self) -> QHBoxLayout:
        bar = QHBoxLayout()
        self.room_lbl = QLabel("Комната")
        self.room_lbl.setStyleSheet("font-weight: bold; color: #d4a33d;")
        self.activity_lbl = QLabel("")
        self.activity_lbl.setStyleSheet("color: #9e9ea4;")

        hist_btn = QPushButton("История мэтчей")
        hist_btn.clicked.connect(self.history_requested.emit)
        back_btn = QPushButton("В лобби")
        back_btn.clicked.connect(self.lobby_requested.emit)

        bar.addWidget(self.room_lbl)
        bar.addSpacing(12)
        bar.addWidget(self.activity_lbl)
        bar.addStretch()
        bar.addWidget(hist_btn)
        bar.addWidget(back_btn)
        return bar

    def _build_left_column(self) -> QVBoxLayout:
        col = QVBoxLayout()
        col.setSpacing(12)

        self.poster_label = QLabel("Загрузка...")
        self.poster_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.poster_label.setFixedSize(290, 430)
        self.poster_label.setStyleSheet("background-color: #2b2b2b; border-radius: 14px;")
        self.poster_label.setScaledContents(True)

        self.like_btn = QPushButton("Лайк (Match)")
        self.like_btn.setObjectName("LikeBtn")
        self.like_btn.clicked.connect(lambda: self.vote_requested.emit("like"))

        self.skip_btn = QPushButton("Скип")
        self.skip_btn.setObjectName("SkipBtn")
        self.skip_btn.clicked.connect(lambda: self.vote_requested.emit("skip"))

        col.addWidget(self.poster_label)
        col.addWidget(self.like_btn)
        col.addWidget(self.skip_btn)
        col.addStretch()
        return col

    def _build_info_card(self) -> QFrame:
        card = QFrame()
        card.setObjectName("Card")
        outer = QVBoxLayout(card)
        outer.setContentsMargins(18, 18, 18, 18)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        container = QWidget()
        container.setStyleSheet("background: transparent;")
        info = QVBoxLayout(container)
        info.setSpacing(12)

        self.title_lbl = QLabel("Название фильма")
        self.title_lbl.setWordWrap(True)
        self.title_lbl.setStyleSheet("font-size: 24px; font-weight: bold; color: #ffffff;")

        self.meta_lbl = QLabel("Жанр | Год | Рейтинг")
        self.meta_lbl.setStyleSheet("font-size: 14px; color: #d4a33d; font-weight: bold;")

        desc_header = QLabel("Описание")
        desc_header.setStyleSheet("font-size: 15px; font-weight: bold; color: #cccccc; margin-top: 6px;")

        self.desc_lbl = QLabel("")
        self.desc_lbl.setWordWrap(True)
        self.desc_lbl.setStyleSheet("color: #e5e5ea; line-height: 1.4;")

        rev_header = QLabel("Отзывы зрителей")
        rev_header.setStyleSheet("font-size: 15px; font-weight: bold; color: #cccccc; margin-top: 10px;")

        self.reviews_container = QVBoxLayout()
        self.reviews_container.setSpacing(10)

        info.addWidget(self.title_lbl)
        info.addWidget(self.meta_lbl)
        info.addWidget(desc_header)
        info.addWidget(self.desc_lbl)
        info.addWidget(rev_header)
        info.addLayout(self.reviews_container)
        info.addStretch()

        scroll.setWidget(container)
        outer.addWidget(scroll)
        return card

    # ---- публичный интерфейс ----
    def set_room(self, room: str):
        self.room_lbl.setText(f"Комната: {room}")

    def set_activity(self, text: str):
        self.activity_lbl.setText(text)

    def _clear_reviews(self):
        while self.reviews_container.count():
            item = self.reviews_container.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def show_finished(self):
        self._clear_reviews()
        self.title_lbl.setText("Подборка закончилась!")
        self.meta_lbl.setText("Вернитесь в лобби, чтобы выбрать другие жанры.")
        self.desc_lbl.setText("")
        self.poster_label.clear()
        self.poster_label.setText("Фильмы закончились")
        self.like_btn.setEnabled(False)
        self.skip_btn.setEnabled(False)

    async def show_movie(self, movie: dict):
        self._clear_reviews()
        self.like_btn.setEnabled(True)
        self.skip_btn.setEnabled(True)

        self.title_lbl.setText(movie["title"])
        self.meta_lbl.setText(
            f"{movie.get('genre', '')}  •  {movie.get('year', '')}  •  Рейтинг: {movie.get('rating', '-')}"
        )
        self.desc_lbl.setText(movie.get("description", "Описание отсутствует."))

        for rev in movie.get("reviews", []):
            self.reviews_container.addWidget(self._make_review_card(rev))

        await self._load_poster(movie.get("poster", ""))

    def _make_review_card(self, rev: dict) -> QFrame:
        card = QFrame()
        card.setObjectName("ReviewCard")
        color = REVIEW_COLORS.get(rev.get("type", "NEUTRAL"), REVIEW_COLOR_DEFAULT)
        card.setStyleSheet(
            f"QFrame#ReviewCard {{ background-color: #2c2c2e; border-left: 4px solid {color}; border-radius: 8px; }}"
        )
        lay = QVBoxLayout(card)
        lay.setContentsMargins(10, 8, 10, 8)
        author = QLabel(rev.get("author", "Зритель"))
        author.setStyleSheet("font-weight: bold; color: #d4a33d; background: transparent;")
        text = QLabel(rev.get("text", ""))
        text.setWordWrap(True)
        text.setStyleSheet("color: #dcdce0; background: transparent;")
        lay.addWidget(author)
        lay.addWidget(text)
        return card

    async def _load_poster(self, url: str):
        if not url:
            self.poster_label.setText("Нет постера")
            return
        headers = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"}
        try:
            async with aiohttp.ClientSession(headers=headers, timeout=aiohttp.ClientTimeout(total=8)) as session:
                async with session.get(url) as resp:
                    if resp.status == 200:
                        pixmap = QPixmap()
                        pixmap.loadFromData(await resp.read())
                        self.poster_label.setPixmap(pixmap)
                    else:
                        self.poster_label.setText(f"Постер недоступен ({resp.status})")
        except Exception:
            self.poster_label.setText("Не удалось загрузить постер")
