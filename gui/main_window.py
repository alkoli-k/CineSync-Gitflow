"""Главное окно: связывает экраны с сетевым слоем."""

import asyncio

from PyQt6.QtWidgets import QMessageBox, QStackedWidget, QVBoxLayout, QWidget

from .config import SCREEN_AUTH, SCREEN_LOBBY, SCREEN_MATCH, SCREEN_SWIPE
from .network import ServerConnection
from .screens.auth_screen import AuthScreen
from .screens.lobby_screen import LobbyScreen
from .screens.match_screen import MatchScreen
from .screens.swipe_screen import SwipeScreen
from .styles import APP_STYLESHEET


def _run(coro):
    asyncio.ensure_future(coro)


class CineSyncClient(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("CineSync")
        self.resize(900, 680)
        self.setStyleSheet(APP_STYLESHEET)

        self.conn = ServerConnection(self.handle_server_message)
        self.current_user: dict | None = None
        self.current_room = ""
        self.movies: list[dict] = []
        self.current_index = 0

        self.auth = AuthScreen()
        self.lobby = LobbyScreen()
        self.swipe = SwipeScreen()
        self.match = MatchScreen()

        self.stack = QStackedWidget()
        # порядок должен совпадать с SCREEN_* из config.py
        for screen in (self.auth, self.lobby, self.swipe, self.match):
            self.stack.addWidget(screen)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.addWidget(self.stack)
        self.stack.setCurrentIndex(SCREEN_AUTH)

        self._connect_signals()

    def _connect_signals(self):
        self.auth.login_requested.connect(lambda u, p: _run(self.do_login(u, p)))
        self.auth.register_requested.connect(lambda u, p, g, f: _run(self.do_register(u, p, g, f)))

        self.lobby.join_room_requested.connect(lambda room: _run(self.join_room(room)))
        self.lobby.submit_prefs_requested.connect(lambda genres: _run(self.submit_prefs(genres)))
        self.lobby.start_requested.connect(lambda genres: _run(self.start_session(genres)))

        self.swipe.vote_requested.connect(lambda vote: _run(self.vote(vote)))
        self.swipe.history_requested.connect(lambda: _run(self.conn.send({"action": "get_history"})))
        self.swipe.lobby_requested.connect(lambda: self.stack.setCurrentIndex(SCREEN_LOBBY))

        self.match.back_requested.connect(lambda: self.stack.setCurrentIndex(SCREEN_SWIPE))
        self.match.sync_requested.connect(lambda state: _run(self.send_player_sync(state)))

    # ================= ОТПРАВКА НА СЕРВЕР =================
    async def send(self, payload: dict):
        if not await self.conn.send(payload):
            self.auth.set_status(f"Не удалось подключиться к серверу: {self.conn.last_error}")

    async def do_login(self, username: str, password: str):
        await self.send({"action": "login", "username": username, "password": password})

    async def do_register(self, username: str, password: str, genres: list, fav_movies: str):
        await self.send({
            "action": "register",
            "username": username,
            "password": password,
            "fav_genres": genres,
            "fav_movies": fav_movies,
        })

    async def join_room(self, room: str):
        self.current_room = room
        await self.send({"action": "join_room", "room": room})
        self.lobby.set_actions_enabled(True)
        self.lobby.set_status(f"Вы в комнате {room}. Выберите жанры и нажмите «Начать выбор фильмов».")

    async def submit_prefs(self, genres: list):
        await self.send({"action": "submit_prefs", "genres": genres})
        self.lobby.set_status("Жанры подтверждены! Ждем остальных или жмите «Начать выбор фильмов».")

    async def start_session(self, genres: list):
        await self.send({"action": "start_session", "genres": genres})

    async def vote(self, vote_type: str):
        if self.current_index >= len(self.movies):
            return
        movie = self.movies[self.current_index]
        await self.send({"action": "vote", "movie": movie["title"], "vote": vote_type})
        self.current_index += 1
        await self._show_current_movie()

    async def send_player_sync(self, state: str):
        self.match.apply_player_state(state)
        self.match.set_sync_status("Вы нажали Play" if state == "play" else "Вы нажали Pause")
        await self.send({"action": "player_sync", "state": state})

    async def _show_current_movie(self):
        if self.current_index >= len(self.movies):
            self.swipe.show_finished()
        else:
            await self.swipe.show_movie(self.movies[self.current_index])

    # ================= ОБРАБОТКА СООБЩЕНИЙ СЕРВЕРА =================
    async def handle_server_message(self, data: dict):
        action = data.get("action")

        if action == "auth_ok":
            self.current_user = data["user"]
            self.lobby.set_profile(self.current_user["username"], self.current_user.get("fav_genres", []))
            self.stack.setCurrentIndex(SCREEN_LOBBY)

        elif action == "auth_error":
            self.auth.set_status(data.get("message", "Ошибка входа"))

        elif action == "room_state":
            self.lobby.set_members(data["room"], data.get("members", []))

        elif action == "loading_deck":
            self.lobby.set_status("Загружаем фильмы с Кинопоиска...")

        elif action == "deck_ready":
            self.movies = data.get("movies", [])
            self.current_index = 0
            self.swipe.set_room(self.current_room)
            self.swipe.set_activity(f"Загружено фильмов: {len(self.movies)}")
            self.stack.setCurrentIndex(SCREEN_SWIPE)
            await self._show_current_movie()

        elif action == "vote_update":
            vote_ru = "лайкнул(а)" if data["vote"] == "like" else "пропустил(а)"
            self.swipe.set_activity(f"{data['user']} {vote_ru} «{data['movie']}»")

        elif action == "match":
            self.match.open_movie(data["movie"])
            self.stack.setCurrentIndex(SCREEN_MATCH)

        elif action == "sync_video":
            state = data.get("state")
            self.match.apply_player_state(state)
            sender = data.get("sender", "Участник")
            self.match.set_sync_status(f"{sender} нажал(а) {state.upper()}")

        elif action == "history_data":
            matches = data.get("matches", [])
            if not matches:
                text = "В этой комнате пока не было мэтчей."
            else:
                text = "\n".join(f"• {m['title']} ({m['year']}) — {m['timestamp']}" for m in matches)
            QMessageBox.information(self, "История мэтчей комнаты", text)
