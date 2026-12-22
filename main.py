import sys
import os
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtCore import Qt, QUrl, QPoint
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QToolBar, QLineEdit,
    QToolButton, QMenu, QWidget, QVBoxLayout,
    QHBoxLayout, QSlider, QLabel, QFrame
)
from PySide6.QtGui import QAction
from PySide6.QtWebEngineCore import QWebEngineProfile
import adblock
import helpers
from browser_window import MyBrowser


# Disable Chromium GPU acceleration
os.environ["QTWEBENGINE_CHROMIUM_FLAGS"] = "--disable-gpu"

#teste de novo commit

if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = MyBrowser()
    # window.startup()
    window.show()

    sys.exit(app.exec())