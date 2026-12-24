from PySide6.QtGui import QAction
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QTabWidget

def create_qaction(text, parent, triggered_action, navigation_bar_parent):
    new_action = QAction(text, parent)
    new_action.triggered.connect(triggered_action)
    navigation_bar_parent.addAction(new_action)
    return new_action

def set_window_default_configurations(parent):
    parent.setWindowTitle("My Browser")
    parent.move(0, 0)
    parent.resize(800, 600)

    # Always on top and frameless
    parent.setWindowFlags(
        parent.windowFlags()
        | Qt.WindowType.WindowStaysOnTopHint
        | Qt.WindowType.FramelessWindowHint
    )

    parent.setWindowOpacity(0.9)

def get_default_stylesheet():
    default_stylesheet = """
            /* General widget appearance */
            QWidget {
                background-color: rgb(10, 10, 10);
                color: rgb(255, 0, 0);
                font: 15px;
                border: 1px solid rgb(255, 0, 0);
                border-radius: 7px;
            }

            /* Main window border */
            QMainWindow {
                background-color: rgb(10, 10, 10);
                border: 1px solid rgb(255, 0, 0);
                border-radius: 7px;
            }

            /* Browser tabs container */
            QTabWidget {
                border: none;
                padding: 0px;
                margin: 0px;
                background-color: rgb(10, 10, 10);
            }

            QTabWidget::pane {
                border: none;
                background-color: rgb(10, 10, 10);
                margin: 0px;
                padding: 0px;
            }

            /* Tab bar */
            QTabBar {
                background-color: rgb(10, 10, 10);
                border: none;
            }

            /* Individual tabs */
            QTabBar::tab {
                background-color: rgb(10, 10, 10);
                color: rgb(255, 0, 0);
                border: 1px solid rgb(100, 0, 0);
                border-radius: 3px;
                padding: 5px 12px;
                margin-right: 2px;
                min-width: 65px;
            }

            /* Selected tab */
            QTabBar::tab:selected {
                background-color: rgb(35, 0, 0);
                color: rgb(255, 50, 50);
                border: 1px solid rgb(255, 0, 0);
            }

            /* Hovered tab */
            QTabBar::tab:hover {
                background-color: rgb(50, 0, 0);
                color: rgb(255, 100, 100);
            }

            /* Browser content container */
            QStackedWidget {
                border: none;
                background-color: rgb(10, 10, 10);
            }
        """
    return default_stylesheet

def create_tabs_bar(close_tab_function, change_tabs_function):
    new_tab_bar = QTabWidget()
    
    new_tab_bar.setTabsClosable(True)

    new_tab_bar.tabCloseRequested.connect(
        close_tab_function
    )

    new_tab_bar.currentChanged.connect(
        change_tabs_function
    )
    return new_tab_bar

def prepare_drag_handle(parent_object):
    parent_object.parent

    parent_object.setFixedWidth(26)
    parent_object.setCursor(Qt.CursorShape.SizeAllCursor)

    parent_object.setStyleSheet("""
        QFrame {
            background: rgb(20, 20, 20);
            border: 1px solid red;
            border-radius: 5px;
        }
    """)