"""
Cortex — PyQt6 Spotlight-style floating window.

Global hotkey: Ctrl+Shift+Space  (show / hide)
Drag anywhere on the window to move it.
System tray icon for quick access.
"""

import sys
import os
import subprocess
import time

import httpx

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QPushButton, QLabel, QScrollArea, QFrame,
    QSystemTrayIcon, QMenu,
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer, QPoint
from PyQt6.QtGui import QFont, QIcon, QColor, QPalette

BACKEND_URL = "http://127.0.0.1:8000"
BACKEND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "backend")


# ── Worker thread ──────────────────────────────────────────────────────────────

class AgentWorker(QThread):
    response_ready = pyqtSignal(str)
    error_occurred  = pyqtSignal(str)

    def __init__(self, query: str):
        super().__init__()
        self.query = query

    def run(self):
        try:
            with httpx.Client(timeout=300.0) as client:
                resp = client.post(f"{BACKEND_URL}/query", json={"text": self.query})
                data = resp.json()
                if data["status"] == "ok":
                    self.response_ready.emit(data["response"])
                else:
                    self.error_occurred.emit(data.get("error", "Unknown error"))
        except Exception as e:
            self.error_occurred.emit(str(e))


# ── Message bubble ─────────────────────────────────────────────────────────────

class MessageBubble(QFrame):
    def __init__(self, text: str, is_user: bool):
        super().__init__()

        layout = QHBoxLayout(self)
        layout.setContentsMargins(6, 2, 6, 2)

        label = QLabel(text)
        label.setWordWrap(True)
        label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        label.setFont(QFont("Segoe UI", 10))
        label.setMaximumWidth(520)

        if is_user:
            label.setStyleSheet(
                "color:#ffffff; background:#0078d4; padding:8px 12px;"
                "border-radius:12px; border-bottom-right-radius:3px;"
            )
            layout.addStretch()
            layout.addWidget(label)
        else:
            label.setStyleSheet(
                "color:#e8e8e8; background:#2a2a2a; padding:8px 12px;"
                "border-radius:12px; border-bottom-left-radius:3px;"
            )
            layout.addWidget(label)
            layout.addStretch()


# ── Main window ────────────────────────────────────────────────────────────────

class CortexWindow(QMainWindow):
    _toggle_signal = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._drag_pos: QPoint | None = None
        self._worker: AgentWorker | None = None
        self._backend: subprocess.Popen | None = None
        self._thinking_label: QLabel | None = None

        self._setup_window()
        self._setup_ui()
        self._setup_tray()
        self._start_backend()
        self._setup_hotkey()
        self._toggle_signal.connect(self.toggle_visibility)

    # ── Window geometry ────────────────────────────────────────────────────────

    def _setup_window(self):
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setMinimumSize(620, 520)
        self.resize(660, 560)

        screen = QApplication.primaryScreen().availableGeometry()
        self.move(
            (screen.width() - self.width()) // 2,
            (screen.height() - self.height()) // 3,
        )

    # ── UI layout ──────────────────────────────────────────────────────────────

    def _setup_ui(self):
        root = QWidget()
        root.setObjectName("root")
        root.setStyleSheet("""
            QWidget#root {
                background: rgba(15, 15, 15, 0.96);
                border: 1px solid rgba(255, 255, 255, 0.09);
                border-radius: 18px;
            }
        """)
        self.setCentralWidget(root)

        vbox = QVBoxLayout(root)
        vbox.setContentsMargins(0, 0, 0, 0)
        vbox.setSpacing(0)

        # ── Title bar ──────────────────────────────────────────────────────────
        title_bar = QWidget()
        title_bar.setFixedHeight(48)
        title_bar.setStyleSheet("background: transparent;")

        hb = QHBoxLayout(title_bar)
        hb.setContentsMargins(18, 0, 10, 0)

        dot = QLabel("◆")
        dot.setFont(QFont("Segoe UI", 13))
        dot.setStyleSheet("color: #0078d4;")

        title = QLabel("Cortex")
        title.setFont(QFont("Segoe UI", 12, QFont.Weight.DemiBold))
        title.setStyleSheet("color: rgba(255,255,255,0.82);")

        close_btn = QPushButton("✕")
        close_btn.setFixedSize(30, 30)
        close_btn.setStyleSheet("""
            QPushButton {
                background: transparent; color: rgba(255,255,255,0.45);
                border: none; border-radius: 15px; font-size: 11px;
            }
            QPushButton:hover { background: rgba(220,50,50,0.85); color: white; }
        """)
        close_btn.clicked.connect(self.hide)

        hb.addWidget(dot)
        hb.addSpacing(6)
        hb.addWidget(title)
        hb.addStretch()
        hb.addWidget(close_btn)

        # ── Scroll area ────────────────────────────────────────────────────────
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("""
            QScrollArea { background: transparent; border: none; }
            QScrollBar:vertical {
                background: transparent; width: 5px; margin: 0;
            }
            QScrollBar::handle:vertical {
                background: rgba(255,255,255,0.18); border-radius: 2px; min-height: 20px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
        """)

        self._msgs_widget = QWidget()
        self._msgs_widget.setStyleSheet("background: transparent;")
        self._msgs_layout = QVBoxLayout(self._msgs_widget)
        self._msgs_layout.setContentsMargins(14, 10, 14, 10)
        self._msgs_layout.setSpacing(10)
        self._msgs_layout.addStretch()
        scroll.setWidget(self._msgs_widget)
        self._scroll = scroll

        # ── Input bar ──────────────────────────────────────────────────────────
        input_bar = QWidget()
        input_bar.setFixedHeight(62)
        input_bar.setStyleSheet("""
            background: rgba(255,255,255,0.04);
            border-top: 1px solid rgba(255,255,255,0.07);
            border-bottom-left-radius: 18px;
            border-bottom-right-radius: 18px;
        """)
        ib = QHBoxLayout(input_bar)
        ib.setContentsMargins(14, 10, 14, 10)

        self._input = QLineEdit()
        self._input.setPlaceholderText("Ask me anything…")
        self._input.setFont(QFont("Segoe UI", 11))
        self._input.setStyleSheet("""
            QLineEdit {
                background: rgba(255,255,255,0.07);
                border: 1px solid rgba(255,255,255,0.11);
                border-radius: 11px;
                color: #f0f0f0;
                padding: 8px 14px;
            }
            QLineEdit:focus { border-color: rgba(0,120,212,0.75); }
        """)
        self._input.returnPressed.connect(self._send)

        send_btn = QPushButton("↑")
        send_btn.setFixedSize(38, 38)
        send_btn.setFont(QFont("Segoe UI", 15, QFont.Weight.Bold))
        send_btn.setStyleSheet("""
            QPushButton {
                background: #0078d4; color: white;
                border: none; border-radius: 19px;
            }
            QPushButton:hover  { background: #005fa3; }
            QPushButton:pressed { background: #004880; }
        """)
        send_btn.clicked.connect(self._send)

        ib.addWidget(self._input)
        ib.addSpacing(8)
        ib.addWidget(send_btn)

        vbox.addWidget(title_bar)
        vbox.addWidget(scroll)
        vbox.addWidget(input_bar)

        self._add_message(
            "Hello! I'm Cortex.\n"
            "I can control your browser, files, notes, email, Office apps, media, and more.\n"
            "What would you like to do?",
            is_user=False,
        )

    # ── Messaging ──────────────────────────────────────────────────────────────

    def _add_message(self, text: str, is_user: bool):
        bubble = MessageBubble(text, is_user)
        self._msgs_layout.insertWidget(self._msgs_layout.count() - 1, bubble)
        QTimer.singleShot(
            30,
            lambda: self._scroll.verticalScrollBar().setValue(
                self._scroll.verticalScrollBar().maximum()
            ),
        )

    def _send(self):
        query = self._input.text().strip()
        if not query:
            return
        self._input.clear()
        self._add_message(query, is_user=True)

        thinking = QLabel("  thinking…")
        thinking.setFont(QFont("Segoe UI", 9))
        thinking.setStyleSheet("color: rgba(255,255,255,0.35); padding: 2px 14px;")
        self._msgs_layout.insertWidget(self._msgs_layout.count() - 1, thinking)
        self._thinking_label = thinking

        self._worker = AgentWorker(query)
        self._worker.response_ready.connect(self._on_response)
        self._worker.error_occurred.connect(self._on_error)
        self._worker.start()

    def _on_response(self, text: str):
        self._clear_thinking()
        self._add_message(text, is_user=False)

    def _on_error(self, error: str):
        self._clear_thinking()
        self._add_message(f"Error: {error}", is_user=False)

    def _clear_thinking(self):
        if self._thinking_label:
            self._thinking_label.deleteLater()
            self._thinking_label = None

    # ── System tray ────────────────────────────────────────────────────────────

    def _setup_tray(self):
        tray = QSystemTrayIcon(self)
        tray.setIcon(self.style().standardIcon(self.style().StandardPixmap.SP_ComputerIcon))
        tray.setToolTip("Cortex  (Ctrl+Shift+Space)")

        menu = QMenu()
        show_act = menu.addAction("Show / Hide")
        show_act.triggered.connect(self.toggle_visibility)
        menu.addSeparator()
        quit_act = menu.addAction("Quit")
        quit_act.triggered.connect(self._quit)

        tray.setContextMenu(menu)
        tray.activated.connect(
            lambda r: self.toggle_visibility()
            if r == QSystemTrayIcon.ActivationReason.DoubleClick
            else None
        )
        tray.show()
        self._tray = tray

    # ── Hotkey ─────────────────────────────────────────────────────────────────

    def _setup_hotkey(self):
        try:
            import keyboard
            keyboard.add_hotkey(
                "ctrl+shift+space",
                lambda: self._toggle_signal.emit(),
                suppress=False,
            )
        except Exception:
            pass

    # ── Visibility ─────────────────────────────────────────────────────────────

    def toggle_visibility(self):
        if self.isVisible():
            self.hide()
        else:
            self.show()
            self.raise_()
            self.activateWindow()
            self._input.setFocus()

    # ── Backend process ────────────────────────────────────────────────────────

    def _start_backend(self):
        try:
            self._backend = subprocess.Popen(
                [sys.executable, "agent_server.py"],
                cwd=BACKEND_DIR,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            # Give the server a moment to start
            QTimer.singleShot(1500, self._check_backend)
        except Exception as e:
            print(f"[Cortex] Could not auto-start backend: {e}")

    def _check_backend(self):
        try:
            with httpx.Client(timeout=3.0) as c:
                c.get(f"{BACKEND_URL}/health")
        except Exception:
            self._add_message(
                "Backend not reachable. Make sure you ran: pip install -r backend/requirements.txt\n"
                "Then start it manually: python backend/agent_server.py",
                is_user=False,
            )

    # ── Drag to move ───────────────────────────────────────────────────────────

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton and self._drag_pos:
            self.move(self.pos() + event.globalPosition().toPoint() - self._drag_pos)
            self._drag_pos = event.globalPosition().toPoint()

    def mouseReleaseEvent(self, event):
        self._drag_pos = None

    # ── Quit ───────────────────────────────────────────────────────────────────

    def _quit(self):
        if self._backend:
            self._backend.terminate()
        QApplication.quit()

    def closeEvent(self, event):
        if self._backend:
            self._backend.terminate()
        event.accept()


# ── Entry point ────────────────────────────────────────────────────────────────

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Cortex")
    app.setQuitOnLastWindowClosed(False)

    # Dark palette so native widgets look right
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor(15, 15, 15))
    palette.setColor(QPalette.ColorRole.WindowText, QColor(240, 240, 240))
    app.setPalette(palette)

    window = CortexWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
