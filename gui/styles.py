"""Общая тёмная тема приложения (QSS)."""

APP_STYLESHEET = """
    QWidget {
        background-color: #1e1e1e;
        color: #f2f2f7;
        font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
        font-size: 14px;
    }
    QFrame#Card {
        background-color: #262628;
        border: 1px solid #353538;
        border-radius: 14px;
    }
    QFrame#ReviewCard {
        background-color: #2c2c2e;
        border-radius: 10px;
        padding: 8px;
    }
    QLineEdit {
        background-color: #2d2d2f;
        border: 1px solid #3f3f42;
        border-radius: 8px;
        padding: 10px;
        color: #ffffff;
    }
    QLineEdit:focus {
        border: 1px solid #d4a33d;
    }
    QPushButton {
        background-color: #3a3a3c;
        color: #ffffff;
        border: none;
        border-radius: 10px;
        padding: 11px 16px;
        font-weight: bold;
        font-size: 14px;
    }
    QPushButton:hover { background-color: #4a4a4d; }
    QPushButton:disabled { background-color: #2c2c2e; color: #666666; }

    QPushButton#PrimaryBtn, QPushButton#LikeBtn {
        background-color: #d4a33d;
        color: #1e1e1e;
    }
    QPushButton#PrimaryBtn:hover, QPushButton#LikeBtn:hover {
        background-color: #c29334;
    }
    QPushButton#SkipBtn {
        background-color: #555555;
        color: #ffffff;
    }
    QPushButton#SkipBtn:hover { background-color: #666666; }

    QTabWidget::pane {
        border: 1px solid #353538;
        border-radius: 10px;
        background-color: #262628;
        padding: 12px;
    }
    QTabBar::tab {
        background-color: #2c2c2e;
        color: #aaaaaa;
        padding: 9px 20px;
        border-top-left-radius: 8px;
        border-top-right-radius: 8px;
        margin-right: 4px;
    }
    QTabBar::tab:selected {
        background-color: #3a3a3c;
        color: #d4a33d;
        font-weight: bold;
    }
    QCheckBox {
        spacing: 8px;
        background: transparent;
    }
    QScrollArea {
        border: none;
        background: transparent;
    }
"""
