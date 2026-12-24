import sys
import os
from PySide6.QtWidgets import QApplication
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