"""Экран 3: мэтч, трейлер и ссылки «где посмотреть»."""

from PyQt6.QtCore import Qt, QUrl, pyqtSignal
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget,
)

try:
    from PyQt6.QtWebEngineWidgets import QWebEngineView
    HAS_WEBENGINE = True
except ImportError:
    HAS_WEBENGINE = False

PLAYER_HTML = """
<!DOCTYPE html>
<html>
<body style="margin:0; background:#000; overflow:hidden;">
    <iframe id="ytplayer" width="100%" height="100%" style="position:fixed; inset:0; border:0;"
        src="https://www.youtube.com/embed/{trailer_id}?enablejsapi=1&rel=0"
        allow="autoplay; encrypted-media" allowfullscreen>
    </iframe>
    <script>
        function controlVideo(funcName) {{
            var iframe = document.getElementById('ytplayer');
            if (iframe && iframe.contentWindow) {{
                iframe.contentWindow.postMessage(
                    JSON.stringify({{"event": "command", "func": funcName, "args": []}}),
                    "*"
                );
            }}
        }}
    </script>
</body>
</html>
"""

NO_TRAILER_HTML = (
    "<body style='background:#1e1e1e;color:#fff;font-family:sans-serif;display:flex;"
    "align-items:center;justify-content:center;height:100vh;'>"
    "Трейлер не найден — откройте поиск в браузере кнопкой ниже.</body>"
)


class MatchScreen(QWidget):
    back_requested = pyqtSignal()
    sync_requested = pyqtSignal(str)   # "play" / "pause"

    def __init__(self):
        super().__init__()
        self.matched_movie: dict | None = None

        main = QVBoxLayout(self)
        main.setContentsMargins(22, 18, 22, 18)
        main.setSpacing(14)

        top = QHBoxLayout()
        self.header_lbl = QLabel("МЭТЧ!")
        self.header_lbl.setStyleSheet("font-size: 22px; font-weight: bold; color: #d4a33d;")
        back_btn = QPushButton("Искать еще")
        back_btn.clicked.connect(self.back_requested.emit)
        top.addWidget(self.header_lbl)
        top.addStretch()
        top.addWidget(back_btn)
        main.addLayout(top)

        if HAS_WEBENGINE:
            self.player = QWebEngineView()
            self.player.setMinimumHeight(390)
            main.addWidget(self.player, stretch=1)
        else:
            self.player = None
            fallback = QLabel(
                "Модуль PyQt6-WebEngine не установлен — установите его командой `pip install PyQt6-WebEngine`,\n"
                "или откройте трейлер в браузере кнопкой ниже."
            )
            fallback.setAlignment(Qt.AlignmentFlag.AlignCenter)
            fallback.setStyleSheet("background-color: #262628; border-radius: 12px; padding: 30px;")
            main.addWidget(fallback, stretch=1)

        main.addLayout(self._build_sync_row())
        main.addWidget(self._build_watch_card())

    def _build_sync_row(self) -> QHBoxLayout:
        row = QHBoxLayout()
        play_btn = QPushButton("▶ Play для всей комнаты")
        play_btn.setObjectName("PrimaryBtn")
        play_btn.clicked.connect(lambda: self.sync_requested.emit("play"))

        pause_btn = QPushButton("⏸ Pause для всей комнаты")
        pause_btn.clicked.connect(lambda: self.sync_requested.emit("pause"))

        open_btn = QPushButton("Открыть трейлер в браузере")
        open_btn.clicked.connect(self._open_trailer_external)

        self.sync_status_lbl = QLabel("")
        self.sync_status_lbl.setStyleSheet("color: #9e9ea4;")

        row.addWidget(play_btn)
        row.addWidget(pause_btn)
        row.addWidget(open_btn)
        row.addStretch()
        row.addWidget(self.sync_status_lbl)
        return row

    def _build_watch_card(self) -> QFrame:
        card = QFrame()
        card.setObjectName("Card")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(16, 12, 16, 12)
        title = QLabel("Где посмотреть фильм полностью:")
        title.setStyleSheet("font-weight: bold; color: #cccccc; background: transparent;")
        lay.addWidget(title)

        self.watch_links_row = QHBoxLayout()
        self.watch_links_row.setSpacing(10)
        lay.addLayout(self.watch_links_row)
        return card

    # ---- публичный интерфейс ----
    def open_movie(self, movie: dict):
        self.matched_movie = movie
        self.header_lbl.setText(f"МЭТЧ! Смотрим: {movie['title']} ({movie.get('year', '')})")
        self.sync_status_lbl.setText("Трейлер загружен")

        if self.player is not None:
            trailer_id = movie.get("trailer_id", "")
            if trailer_id:
                self.player.setHtml(PLAYER_HTML.format(trailer_id=trailer_id), QUrl("https://www.youtube.com"))
            else:
                self.player.setHtml(NO_TRAILER_HTML)

        while self.watch_links_row.count():
            item = self.watch_links_row.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for link in movie.get("watch_links", []):
            btn = QPushButton(f"Смотреть на {link['name']}")
            btn.clicked.connect(lambda checked=False, url=link["url"]: QDesktopServices.openUrl(QUrl(url)))
            self.watch_links_row.addWidget(btn)
        self.watch_links_row.addStretch()

    def apply_player_state(self, state: str):
        if self.player is not None:
            js_func = "playVideo" if state == "play" else "pauseVideo"
            self.player.page().runJavaScript(f"controlVideo('{js_func}');")

    def set_sync_status(self, text: str):
        self.sync_status_lbl.setText(text)

    def _open_trailer_external(self):
        if self.matched_movie:
            url = self.matched_movie.get("trailer_watch_url", "")
            if url:
                QDesktopServices.openUrl(QUrl(url))
