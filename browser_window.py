
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QLabel,
    QToolBar,
    QLineEdit,
    QToolButton,
    QMenu,
    QSlider,
    QTabWidget
)

from PySide6.QtGui import QAction
from PySide6.QtCore import Qt, QUrl

from PySide6.QtWebEngineCore import QWebEngineProfile
from PySide6.QtWebEngineWidgets import QWebEngineView

import adblock
import helpers
import sys
import os


# Disable Chromium GPU acceleration
os.environ["QTWEBENGINE_CHROMIUM_FLAGS"] = "--disable-gpu"


class WindowDragHandle(QFrame):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setFixedWidth(26)
        self.setCursor(Qt.CursorShape.SizeAllCursor)

        self.setStyleSheet("""
            QFrame {
                background: rgb(20, 20, 20);
                border: 1px solid red;
                border-radius: 5px;
            }
        """)

        self.drag_position = None

        layout = QVBoxLayout(self)

        label = QLabel("⋮\n⋮\n⋮")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet("color: red; border: none;")

        layout.addWidget(label)

    def mousePressEvent(self, event):

        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = event.globalPosition().toPoint()
            self.window_position = self.window().pos()

    def mouseMoveEvent(self, event):

        if self.drag_position is not None:

            difference = (
                event.globalPosition().toPoint()
                - self.drag_position
            )

            self.window().move(
                self.window_position + difference
            )

    def mouseReleaseEvent(self, event):

        self.drag_position = None


class MyBrowser(QMainWindow):

    def __init__(self):
        super().__init__()

        helpers.set_window_default_configurations(self)

        # Stylesheet

        self.stylesheet_padrao = helpers.get_default_stylesheet()


        self.setStyleSheet(self.stylesheet_padrao)

        # Native ad blocker
        self.ad_blocker = adblock.AdBlocker(self)

        profile = QWebEngineProfile.defaultProfile()
        profile.setUrlRequestInterceptor(self.ad_blocker)

        # Browser tabs
        self.tabs = helpers.create_tabs_bar(self.close_tab, self.change_tab)

        # Create settings panel
        self.create_settings_panel()

        # Create draggable handle
        self.drag_handle = WindowDragHandle()
        self.drag_handle.hide()

        # Create navigation toolbar
        self.create_toolbar()

        # Central layout
        central_widget = QWidget()

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(3)

        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)

        content_layout.addWidget(self.settings_panel)
        content_layout.addWidget(self.tabs)

        main_layout.addLayout(content_layout)
        main_layout.addWidget(self.drag_handle)

        self.setCentralWidget(central_widget)

        # Initial browser tab
        self.create_new_tab("https://www.google.com")

    # --------------------------------------------------
    # BROWSER TOOLBAR
    # --------------------------------------------------

    def create_toolbar(self):

        navbar = QToolBar("Navigation")
        navbar.setStyleSheet(self.stylesheet_padrao)

        # Back button
        btn_back = helpers.create_qaction(
            "<-",
            self,
            lambda: self.current_browser().back(),
            navbar
        )

        # Forward button
        btn_forward = helpers.create_qaction(
            "->",
            self,
            lambda: self.current_browser().forward(),
            navbar
        )

        # Reload button
        btn_reload = helpers.create_qaction(
            "REL",
            self,
            lambda: self.current_browser().reload(),
            navbar
        )

        # URL bar
        self.url_bar = QLineEdit()
        self.url_bar.setPlaceholderText("Insert URL...")

        navbar.addWidget(self.url_bar)

        self.url_bar.returnPressed.connect(
            self.navigate_to_url
        )

        # Menu button
        menu_button = self.create_menu_button()
        navbar.addWidget(menu_button)

        # New tab button
        btn_new_tab = QToolButton()
        btn_new_tab.setText("+")

        btn_new_tab.clicked.connect(
            lambda: self.create_new_tab()
        )

        navbar.addWidget(btn_new_tab)

        # Add toolbar
        self.addToolBar(navbar)

    # --------------------------------------------------
    # TAB MANAGEMENT
    # --------------------------------------------------

    def current_browser(self):

        return self.tabs.currentWidget()


    def create_new_tab(self, url="https://www.google.com"):

        # Create browser instance
        browser = QWebEngineView()

        # Update URL bar when navigating
        browser.urlChanged.connect(
            lambda url, view=browser:
            self.update_url_bar(url, view)
        )

        # Update tab title
        browser.titleChanged.connect(
            lambda title, view=browser:
            self.update_tab_title(title, view)
        )

        # Add tab
        index = self.tabs.addTab(browser, "New Tab")

        self.tabs.setCurrentIndex(index)

        # Load website
        browser.setUrl(QUrl(url))

        # Apply current zoom
        browser.setZoomFactor(
            self.zoom_slider.value() / 100
        )

        return browser


    def close_tab(self, index):

        # Keep at least one tab open
        if self.tabs.count() == 1:

            browser = self.tabs.currentWidget()

            browser.setUrl(
                QUrl("https://www.google.com")
            )

            self.tabs.setTabText(index, "New Tab")

            return

        # Remove selected tab
        widget = self.tabs.widget(index)

        self.tabs.removeTab(index)

        widget.deleteLater()


    def change_tab(self, index):

        browser = self.tabs.widget(index)

        if browser is None:
            return

        # Update URL bar
        self.url_bar.setText(
            browser.url().toString()
        )

        # Update zoom slider to match active tab
        zoom_value = round(
            browser.zoomFactor() * 100
        )

        self.zoom_slider.blockSignals(True)

        self.zoom_slider.setValue(zoom_value)

        self.zoom_slider.blockSignals(False)

        self.zoom_label.setText(
            f"Zoom: {zoom_value}%"
        )


    def update_url_bar(self, url, browser):

        # Only update active tab
        if browser == self.current_browser():

            self.url_bar.setText(
                url.toString()
            )


    def update_tab_title(self, title, browser):

        index = self.tabs.indexOf(browser)

        if index == -1:
            return

        if not title:
            title = "New Tab"

        self.tabs.setTabText(index, title)

    # --------------------------------------------------
    # MENU BUTTON
    # --------------------------------------------------

    def create_menu_button(self):

        menu_button = QToolButton()

        menu_button.setPopupMode(
            QToolButton.ToolButtonPopupMode.InstantPopup
        )

        menu_button.setArrowType(
            Qt.ArrowType.NoArrow
        )

        menu_button.setText("☰")

        # Menu
        browser_menu = QMenu(menu_button)

        # Show/hide settings panel
        self.controls_action = QAction(
            "Show controls", self
        )

        self.controls_action.setCheckable(True)

        self.controls_action.toggled.connect(
            self.settings_panel.setVisible
        )

        # Show/hide draggable handle
        self.drag_action = QAction(
            "Move window", self
        )

        self.drag_action.setCheckable(True)

        self.drag_action.toggled.connect(
            self.drag_handle.setVisible
        )

        # Ad blocker toggle
        self.adblock_action = QAction(
            "Block advertisements", self
        )

        self.adblock_action.setCheckable(True)
        self.adblock_action.setChecked(True)

        self.adblock_action.toggled.connect(
            self.ad_blocker.toggle
        )

        # Show/hide tabs
        self.tabs_action = QAction(
            "Show tabs", self
        )

        self.tabs_action.setCheckable(True)
        self.tabs_action.setChecked(True)

        self.tabs_action.toggled.connect(
            self.tabs.tabBar().setVisible
        )


        # Add menu options
        browser_menu.addAction(self.controls_action)
        browser_menu.addAction(self.drag_action)
        browser_menu.addAction(self.adblock_action)
        browser_menu.addAction(self.tabs_action)

        # Minimize
        minimize_action = helpers.create_qaction(
            "Minimize",
            self,
            self.showMinimized,
            browser_menu
        )

        # Close
        option_close = helpers.create_qaction(
            "Close",
            self,
            self.close,
            browser_menu
        )
        
        browser_menu.addSeparator()

        # Connect menu
        menu_button.setMenu(browser_menu)

        # Customize style
        menu_button.setStyleSheet("""
            QToolButton::menu-indicator {
                image: none;
                width: 0px;
            }
        """)

        browser_menu.setStyleSheet(
            self.stylesheet_padrao
        )

        return menu_button

    # --------------------------------------------------
    # URL NAVIGATION
    # --------------------------------------------------

    def navigate_to_url(self):

        text = self.url_bar.text().strip()

        if not text:
            return

        if (
            "://" not in text
            and "." in text
            and " " not in text
        ):

            url = QUrl.fromUserInput(text)

        else:

            url = QUrl(
                "https://www.google.com/search?q=" + text
            )

        self.current_browser().setUrl(url)

    # --------------------------------------------------
    # SETTINGS PANEL
    # --------------------------------------------------

    def create_settings_panel(self):

        self.settings_panel = QWidget()

        self.settings_panel.setStyleSheet(
            self.stylesheet_padrao
        )

        layout = QVBoxLayout(self.settings_panel)

        # Opacity slider
        self.opacity_label = QLabel("Opacity: 90%")

        self.opacity_slider = QSlider(
            Qt.Orientation.Horizontal
        )

        self.opacity_slider.setRange(20, 100)
        self.opacity_slider.setValue(90)

        self.opacity_slider.valueChanged.connect(
            self.change_opacity
        )

        layout.addWidget(self.opacity_label)
        layout.addWidget(self.opacity_slider)

        # Zoom slider
        self.zoom_label = QLabel("Zoom: 100%")

        self.zoom_slider = QSlider(
            Qt.Orientation.Horizontal
        )

        self.zoom_slider.setRange(25, 200)
        self.zoom_slider.setValue(100)

        self.zoom_slider.valueChanged.connect(
            self.change_zoom
        )

        layout.addWidget(self.zoom_label)
        layout.addWidget(self.zoom_slider)

        # Window width slider
        self.width_label = QLabel(
            "Window width: 800 px"
        )

        self.width_slider = QSlider(
            Qt.Orientation.Horizontal
        )

        self.width_slider.setRange(400, 1600)
        self.width_slider.setValue(800)

        self.width_slider.valueChanged.connect(
            self.change_width
        )

        layout.addWidget(self.width_label)
        layout.addWidget(self.width_slider)

        # Window height slider
        self.height_label = QLabel(
            "Window height: 600 px"
        )

        self.height_slider = QSlider(
            Qt.Orientation.Horizontal
        )

        self.height_slider.setRange(300, 1200)
        self.height_slider.setValue(600)

        self.height_slider.valueChanged.connect(
            self.change_height
        )

        layout.addWidget(self.height_label)
        layout.addWidget(self.height_slider)

        # Hide controls button
        hide_button = QToolButton()

        hide_button.setText("Hide controls")

        hide_button.clicked.connect(
            lambda: self.controls_action.setChecked(False)
        )

        layout.addWidget(hide_button)

        self.settings_panel.hide()

    # --------------------------------------------------
    # SETTINGS FUNCTIONS
    # --------------------------------------------------

    def change_opacity(self, value):

        self.setWindowOpacity(value / 100)

        self.opacity_label.setText(
            f"Opacity: {value}%"
        )


    def change_zoom(self, value):

        self.current_browser().setZoomFactor(
            value / 100
        )

        self.zoom_label.setText(
            f"Zoom: {value}%"
        )


    def change_width(self, value):

        self.resize(value, self.height())

        self.width_label.setText(
            f"Window width: {value} px"
        )


    def change_height(self, value):

        self.resize(self.width(), value)

        self.height_label.setText(
            f"Window height: {value} px"
        )


# --------------------------------------------------
# APPLICATION
# --------------------------------------------------

if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = MyBrowser()

    window.show()

    sys.exit(app.exec())
