"""Точка входа GUI. Запуск из корня репозитория: python -m gui.main"""

import asyncio
import sys

import qasync
from PyQt6.QtWidgets import QApplication

from .main_window import CineSyncClient


def main():
    app = QApplication(sys.argv)
    loop = qasync.QEventLoop(app)
    asyncio.set_event_loop(loop)

    window = CineSyncClient()
    window.show()

    with loop:
        loop.run_forever()


if __name__ == "__main__":
    main()
