"""Motion-Ox desktop chat UI and one-second logo intro."""
import ctypes
import html
import importlib.util
import json
import os
import pathlib
import re
import socket
import subprocess
import sys
import threading
import time
import uuid
import urllib.error
import urllib.request

from PySide6.QtCore import QEasingCurve, QEvent, QObject, QPropertyAnimation, QRect, QRunnable, QThreadPool, QTimer, Signal, Qt
from PySide6.QtGui import QColor, QFont, QIcon, QPixmap
from PySide6.QtWidgets import (
    QApplication, QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFileDialog, QFormLayout,
    QFrame, QHBoxLayout, QLabel, QLineEdit, QMainWindow, QMessageBox, QPushButton,
    QInputDialog, QMenu, QScrollArea, QSizePolicy, QTextBrowser, QTextEdit, QVBoxLayout, QWidget,
)


def resource_path(name):
    root = pathlib.Path(getattr(sys, "_MEIPASS", pathlib.Path(__file__).resolve().parent))
    return root / name


spec = importlib.util.spec_from_file_location("motion_ox_core", resource_path("Motion-Ox.py"))
core = importlib.util.module_from_spec(spec)
spec.loader.exec_module(core)
APP_DIR = pathlib.Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else pathlib.Path(__file__).resolve().parent
core.CONFIG_FILE = APP_DIR / ".motion_ox_config.json"
UI_CONFIG_FILE = APP_DIR / ".motion_ox_desktop.json"
CHAT_HISTORY_FILE = APP_DIR / "motion_ox_chats.json"
LOGO_FILE = resource_path("motion-ox-brand.png")
APP_ICON_FILE = resource_path("motion-ox-icon.png")


class WorkerSignals(QObject):
    done = Signal(str)


class ReplyWorker(QRunnable):
    def __init__(self, agent, prompt):
        super().__init__()
        self.agent, self.prompt, self.signals = agent, prompt, WorkerSignals()

    def run(self):
        try:
            result = self.agent.ask(self.prompt)
        except Exception as exc:
            result = f"Error: {exc}"
        self.signals.done.emit(result)


class Splash(QWidget):
    """A one-second intro: emblem zooms, then MOT / ION / -OX fly apart."""
    def __init__(self, finished):
        super().__init__(None)
        self.finished = finished
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.SplashScreen)
        self.setFixedSize(900, 600)
        self.setStyleSheet("background:#0d0f12;")
        screen = QApplication.primaryScreen().availableGeometry()
        self.move(screen.center().x() - 450, screen.center().y() - 300)
        source = QPixmap(str(LOGO_FILE))
        emblem = source.copy(350, 160, 1350, 1320)
        self.mark = QLabel(self)
        self.mark.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.mark.setScaledContents(True)
        self.mark.setPixmap(emblem)
        cx = 450
        self.mark.setGeometry(cx - 80, 65, 160, 160)

        # Crops preserve the supplied wordmark's own letter shapes and colors.
        pieces = [(source.copy(235, 1500, 610, 300), "mot"),
                  (source.copy(845, 1500, 465, 300), "ion"),
                  (source.copy(1305, 1500, 520, 300), "-ox")]
        self.words = []
        total_width = sum(int(pix.width() * 0.42) for pix, _ in pieces) + 10
        x = (900 - total_width) // 2
        for pix, _ in pieces:
            label = QLabel(self)
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setPixmap(pix)
            label.setScaledContents(True)
            w = int(pix.width() * 0.42)
            h = int(pix.height() * 0.42)
            label.setGeometry(x, 390, w, h)
            self.words.append(label)
            x += w + 5
        self.animations = []

    def start(self):
        self.show()
        zoom_in = QPropertyAnimation(self.mark, b"geometry", self)
        zoom_in.setDuration(300)
        zoom_in.setStartValue(QRect(370, 145, 160, 160))
        zoom_in.setEndValue(QRect(255, 30, 390, 390))
        zoom_in.setEasingCurve(QEasingCurve.Type.OutBack)
        zoom_out = QPropertyAnimation(self.mark, b"geometry", self)
        zoom_out.setDuration(250)
        zoom_out.setStartValue(QRect(255, 30, 390, 390))
        zoom_out.setEndValue(QRect(335, 110, 230, 230))
        zoom_out.setEasingCurve(QEasingCurve.Type.InOutCubic)
        zoom_in.finished.connect(zoom_out.start)
        self.animations.extend([zoom_in, zoom_out])
        zoom_in.start()
        QTimer.singleShot(540, self._fly_words)
        QTimer.singleShot(1000, self._finish)

    def _fly_words(self):
        targets = [QRect(-500, 390, self.words[0].width(), self.words[0].height()),
                   QRect(self.words[1].x(), 700, self.words[1].width(), self.words[1].height()),
                   QRect(920, 390, self.words[2].width(), self.words[2].height())]
        for label, target in zip(self.words, targets):
            anim = QPropertyAnimation(label, b"geometry", self)
            anim.setDuration(440)
            anim.setEndValue(target)
            anim.setEasingCurve(QEasingCurve.Type.InCubic)
            anim.start()
            self.animations.append(anim)

    def _finish(self):
        self.close()
        self.finished()


class SettingsDialog(QDialog):
    DEFAULT_MODELS = {
        "Gemini": "gemini-2.5-flash",
        "Ollama": "qwen2.5-coder:3b",
        "OpenAI": "gpt-4.1-mini",
        "NVIDIA": "nvidia/nemotron-3-ultra-550b-a55b",
    }

    def __init__(self, parent, backend, model, key, workspace, auto_approve=False, allow_all_drives=True):
        super().__init__(parent)
        self.setWindowTitle("Motion-Ox settings")
        self.setMinimumWidth(470)
        layout = QFormLayout(self)
        self.backend = QComboBox()
        self.backend.addItems(["Gemini", "Ollama", "OpenAI", "NVIDIA"])
        self.backend.setCurrentText(backend)
        self.model = QLineEdit(model)
        self.backend.currentTextChanged.connect(self._on_backend_changed)
        self.key = QLineEdit(key)
        self.key.setEchoMode(QLineEdit.EchoMode.Password)
        self.folder = QLineEdit(workspace)
        browse = QPushButton("Browse")
        folderrow = QHBoxLayout()
        folderrow.addWidget(self.folder, 1)
        folderrow.addWidget(browse)
        browse.clicked.connect(self._browse)
        self.auto_approve = QCheckBox("Auto-approve commands and workbook actions")
        self.auto_approve.setChecked(auto_approve)
        self.allow_all_drives = QCheckBox("Allow access across all drives (C:, D:, etc.)")
        self.allow_all_drives.setChecked(allow_all_drives)
        layout.addRow("Provider", self.backend)
        layout.addRow("Model", self.model)
        layout.addRow("API key (selected provider)", self.key)
        layout.addRow("Workspace folder", folderrow)
        layout.addRow("", self.auto_approve)
        layout.addRow("", self.allow_all_drives)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def _on_backend_changed(self, provider):
        cur = self.model.text().strip()
        if not cur or cur in self.DEFAULT_MODELS.values() or cur == "gemini-3.8-flash":
            self.model.setText(self.DEFAULT_MODELS.get(provider, cur))

    def _browse(self):
        folder = QFileDialog.getExistingDirectory(self, "Choose workspace", self.folder.text())
        if folder:
            self.folder.setText(folder)


class MotionOxWindow(QMainWindow):
    confirm_requested = Signal(str, object, object)
    MODEL_LABELS = {
        "OpenAI": "MOTION-OX.Thunder.1",
        "NVIDIA": "MOTION-OX.shadow.2",
        "Gemini": "MOTION-OX.light.3",
        "Ollama": "MOTION-OX.builder.4",
    }

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Motion-Ox")
        self.setWindowIcon(QIcon(str(APP_ICON_FILE)))
        self.resize(1240, 820)
        self.setMinimumSize(900, 620)
        self.agent = core.MotionOxAgent()
        self.pool = QThreadPool.globalInstance()
        self.confirm_requested.connect(self._show_confirm_dialog)
        try:
            saved = json.loads(UI_CONFIG_FILE.read_text(encoding="utf-8"))
        except Exception:
            saved = {}
        env_backend = "Gemini" if os.getenv("GEMINI_API_KEY") else ("OpenAI" if os.getenv("OPENAI_API_KEY") else ("NVIDIA" if os.getenv("NVIDIA_API_KEY") else None))
        self.backend = saved.get("backend") or env_backend or (self.agent.provider.capitalize() if self.agent.provider in ("gemini", "openai", "nvidia", "ollama") else "Ollama")
        if self.backend == "Openai":
            self.backend = "OpenAI"
        default_model = SettingsDialog.DEFAULT_MODELS.get(self.backend, "qwen2.5-coder:3b")
        self.model = saved.get("model") or default_model
        if self.model == "gemini-3.8-flash":
            self.model = "gemini-2.5-flash"
        self.key = {"Gemini": os.getenv("GEMINI_API_KEY", ""), "OpenAI": os.getenv("OPENAI_API_KEY", ""), "NVIDIA": os.getenv("NVIDIA_API_KEY", "")}.get(self.backend, "") or self.agent.api_key or ""
        self.workspace = saved.get("workspace") or str(APP_DIR / "Workspace")
        self.auto_approve = saved.get("auto_approve", False)
        self.allow_all_drives = saved.get("allow_all_drives", True)
        self.agent.auto_approve = self.auto_approve
        self.agent.confirm_callback = self._confirm_from_worker
        core.ALLOW_ALL_DRIVES = self.allow_all_drives
        pathlib.Path(self.workspace).mkdir(parents=True, exist_ok=True)
        core.WORKSPACE = pathlib.Path(self.workspace).expanduser().resolve()
        self.chats = self._load_chats()
        self.active_chat_id = self.chats.get("active_chat_id")
        self.is_generating = False
        self.scroll_animation = None
        self.navigation_buttons = []
        valid_ids = {chat.get("id") for chat in self.chats["chats"]}
        if self.active_chat_id not in valid_ids:
            self.active_chat_id = None
        if self.active_chat_id is None and self.chats["chats"]:
            latest = max(self.chats["chats"], key=lambda chat: chat.get("updated", 0))
            self.active_chat_id = latest.get("id")
        if self.active_chat_id is None:
            self._create_chat()
        self._build_ui()
        self._restore_active_chat()
        self._refresh_history_list()

    @staticmethod
    def _load_chats():
        try:
            data = json.loads(CHAT_HISTORY_FILE.read_text(encoding="utf-8"))
            chats = data.get("chats", [])
            if not isinstance(chats, list):
                chats = []
            chats = [
                chat for chat in chats
                if isinstance(chat, dict) and chat.get("id") and isinstance(chat.get("messages", []), list)
            ]
            return {"chats": chats, "active_chat_id": data.get("active_chat_id")}
        except (OSError, ValueError, TypeError, AttributeError):
            return {"chats": [], "active_chat_id": None}

    def _create_chat(self):
        chat = {"id": uuid.uuid4().hex, "title": "New chat", "messages": [], "updated": time.time()}
        self.chats["chats"].append(chat)
        self.active_chat_id = chat["id"]
        self._save_chats()
        return chat

    def _active_chat(self):
        return next((chat for chat in self.chats["chats"] if chat.get("id") == self.active_chat_id), None)

    def _save_chats(self):
        self.chats["active_chat_id"] = self.active_chat_id
        try:
            CHAT_HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
            CHAT_HISTORY_FILE.write_text(json.dumps(self.chats, ensure_ascii=False, indent=2), encoding="utf-8")
        except OSError as exc:
            if hasattr(self, "status"):
                self.status.setText(f"Chat save error: {exc}")

    def _restore_active_chat(self):
        chat = self._active_chat()
        self.agent.history.clear()
        self.chat.clear()
        if not chat or not chat.get("messages"):
            self._show_welcome()
            return
        for message in chat["messages"]:
            who = message.get("who", "")
            content = message.get("content", "")
            if not isinstance(content, str):
                continue
            self._append_message(who, content)
            if who == "You":
                self.agent.history.append({"role": "user", "content": content})
            elif who == "MOTION-OX":
                self.agent.history.append({"role": "assistant", "content": content})

    def _refresh_history_list(self):
        if not hasattr(self, "history_list"):
            return
        while self.history_list.count():
            item = self.history_list.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
        self.navigation_buttons = [self.new_chat_button] if hasattr(self, "new_chat_button") else []
        recent = sorted(self.chats["chats"], key=lambda chat: chat.get("updated", 0), reverse=True)[:12]
        for chat in recent:
            title = str(chat.get("title") or "New chat")
            display_title = title if len(title) <= 28 else title[:27] + "…"
            button = QPushButton(display_title)
            button.setObjectName("historyChat")
            button.setToolTip(title)
            if chat.get("id") == self.active_chat_id:
                button.setStyleSheet("background:#292a2f;border-color:#45464d;")
            chat_id = chat.get("id")
            button.clicked.connect(lambda checked=False, cid=chat_id: self.open_chat(cid))
            row = QWidget()
            row_layout = QHBoxLayout(row)
            row_layout.setContentsMargins(0, 0, 0, 0)
            row_layout.setSpacing(2)
            row_layout.addWidget(button, 1)
            actions = QPushButton("⋯")
            actions.setObjectName("chatActions")
            actions.setFixedWidth(30)
            actions.setToolTip("Rename or delete chat")
            actions.clicked.connect(lambda checked=False, cid=chat_id, btn=actions: self._show_chat_menu(cid, btn))
            row_layout.addWidget(actions)
            self.history_list.addWidget(row)
            self.navigation_buttons.append(button)
            self.navigation_buttons.append(actions)
        self.history_list.addStretch(1)
        self._set_navigation_enabled(not self.is_generating)

    def _show_chat_menu(self, chat_id, button):
        chat = next((item for item in self.chats["chats"] if item.get("id") == chat_id), None)
        if chat is None or self.is_generating:
            return
        menu = QMenu(self)
        rename_action = menu.addAction("Rename chat")
        delete_action = menu.addAction("Delete chat")
        chosen = menu.exec(button.mapToGlobal(button.rect().bottomLeft()))
        if chosen == rename_action:
            title, accepted = QInputDialog.getText(self, "Rename chat", "Chat name:", text=str(chat.get("title") or "New chat"))
            title = title.strip()
            if accepted and title:
                chat["title"] = title[:80]
                chat["updated"] = time.time()
                self._save_chats()
                self._refresh_history_list()
        elif chosen == delete_action:
            title = str(chat.get("title") or "New chat")
            answer = QMessageBox.question(
                self, "Delete chat", f"Delete '{title}' and its saved messages?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if answer != QMessageBox.StandardButton.Yes:
                return
            self.chats["chats"] = [item for item in self.chats["chats"] if item.get("id") != chat_id]
            if self.active_chat_id == chat_id:
                if self.chats["chats"]:
                    self.active_chat_id = max(self.chats["chats"], key=lambda item: item.get("updated", 0)).get("id")
                else:
                    self.active_chat_id = None
                    self._create_chat()
                self._restore_active_chat()
            self._save_chats()
            self._refresh_history_list()

    def _set_navigation_enabled(self, enabled):
        for button in getattr(self, "navigation_buttons", []):
            button.setEnabled(enabled)

    def open_chat(self, chat_id):
        if self.is_generating or not any(chat.get("id") == chat_id for chat in self.chats["chats"]):
            return
        self.active_chat_id = chat_id
        self._restore_active_chat()
        self._save_chats()
        self._refresh_history_list()

    def _build_ui(self):
        root = QWidget()
        outer = QHBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(258)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(14, 16, 14, 14)
        brand = QHBoxLayout()
        logo = QLabel()
        logo.setFixedSize(38, 38)
        logo.setScaledContents(True)
        logo.setPixmap(QPixmap(str(LOGO_FILE)).copy(350, 160, 1350, 1320))
        brand.addWidget(logo)
        word = QLabel("MOTION-OX")
        word.setObjectName("brand")
        brand.addWidget(word)
        brand.addStretch()
        side.addLayout(brand)
        new_chat = QPushButton("＋   New chat")
        new_chat.setObjectName("newChat")
        new_chat.clicked.connect(self.new_chat)
        self.new_chat_button = new_chat
        side.addWidget(new_chat)
        section = QLabel("RECENT")
        section.setObjectName("sectionLabel")
        side.addWidget(section)
        history_host = QWidget()
        self.history_list = QVBoxLayout(history_host)
        self.history_list.setContentsMargins(0, 0, 0, 0)
        self.history_list.setSpacing(4)
        history_scroll = QScrollArea()
        history_scroll.setWidgetResizable(True)
        history_scroll.setFrameShape(QFrame.Shape.NoFrame)
        history_scroll.setWidget(history_host)
        side.addWidget(history_scroll, 1)
        side.addStretch()
        settings_button = QPushButton("⚙   Settings")
        settings_button.setObjectName("sideButton")
        settings_button.clicked.connect(self.open_settings)
        side.addWidget(settings_button)
        self.workspace_label = QLabel(f"Workspace: {self.workspace}")
        self.workspace_label.setObjectName("subtle")
        side.addWidget(self.workspace_label)
        outer.addWidget(sidebar)

        main = QWidget()
        main_layout = QVBoxLayout(main)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        top = QFrame()
        top.setObjectName("topbar")
        top_layout = QHBoxLayout(top)
        top_layout.setContentsMargins(26, 10, 24, 10)
        self.model_badge = QLabel(self._model_badge_text())
        self.model_badge.setObjectName("modelBadge")
        top_layout.addWidget(self.model_badge)
        top_layout.addStretch()
        self.status = QLabel(f"{self.backend} · Ready")
        self.status.setObjectName("status")
        top_layout.addWidget(self.status)
        main_layout.addWidget(top)

        self.chat = QTextBrowser()
        self.chat.setObjectName("chatTranscript")
        self.chat.setOpenExternalLinks(True)
        self.chat.setFrameShape(QFrame.Shape.NoFrame)
        main_layout.addWidget(self.chat, 1)

        self.thinking = QFrame()
        self.thinking.setObjectName("thinking")
        thinking_layout = QHBoxLayout(self.thinking)
        thinking_layout.setContentsMargins(50, 0, 50, 4)
        thinking_layout.setSpacing(12)
        before = QFrame()
        before.setObjectName("thinkingRule")
        before.setFrameShape(QFrame.Shape.HLine)
        label = QLabel("Thinking")
        label.setObjectName("thinkingLabel")
        after = QFrame()
        after.setObjectName("thinkingRule")
        after.setFrameShape(QFrame.Shape.HLine)
        thinking_layout.addWidget(before, 1)
        thinking_layout.addWidget(label)
        thinking_layout.addWidget(after, 1)
        self.thinking.hide()
        main_layout.addWidget(self.thinking)

        composer_wrap = QWidget()
        composer_layout = QVBoxLayout(composer_wrap)
        composer_layout.setContentsMargins(50, 8, 50, 20)
        composer = QFrame()
        composer.setObjectName("composer")
        composer_box = QVBoxLayout(composer)
        composer_box.setContentsMargins(16, 12, 12, 10)
        self.prompt = QTextEdit()
        self.prompt.setObjectName("prompt")
        self.prompt.setPlaceholderText("Message Motion-Ox")
        self.prompt.setFixedHeight(74)
        self.prompt.installEventFilter(self)
        composer_box.addWidget(self.prompt)
        controls = QHBoxLayout()
        hint = QLabel("Enter to send · Shift+Enter for a new line")
        hint.setObjectName("subtle")
        controls.addWidget(hint)
        controls.addStretch()
        self.send_button = QPushButton("↑")
        self.send_button.setObjectName("sendButton")
        self.send_button.setFixedSize(38, 36)
        self.send_button.clicked.connect(self.send)
        controls.addWidget(self.send_button)
        composer_box.addLayout(controls)
        composer_layout.addWidget(composer)
        main_layout.addWidget(composer_wrap)
        outer.addWidget(main, 1)
        self.setCentralWidget(root)
        self.setStyleSheet(self._style())

    def _style(self):
        return """
        QMainWindow, QWidget { background:#17181b; color:#e9e9ec; font-family:'Segoe UI'; font-size:14px; }
        QFrame#sidebar { background:#111214; border-right:1px solid #292a2f; }
        QLabel#brand { font-size:15px; font-weight:700; letter-spacing:1px; color:#f2f2f4; }
        QPushButton { color:#e9e9ec; background:#25262a; border:1px solid #34353a; border-radius:9px; padding:10px 12px; text-align:left; }
        QPushButton:hover { background:#303136; }
        QPushButton#newChat { margin-top:18px; margin-bottom:22px; background:#1a1b1f; }
        QPushButton#historyChat { background:transparent; border:0; padding:8px; color:#c5c6cb; text-align:left; }
        QPushButton#historyChat:hover { background:#202125; }
        QPushButton#sideButton { background:transparent; border:0; }
        QLabel#sectionLabel { color:#85868d; font-size:10px; font-weight:700; letter-spacing:1.3px; padding:2px 8px 8px; }
        QLabel#subtle { color:#777980; font-size:11px; }
        QFrame#topbar { background:#17181b; border-bottom:1px solid #292a2f; }
        QLabel#modelBadge { background:#202125; color:#d9d9de; border:1px solid #33343a; border-radius:13px; padding:6px 11px; }
        QLabel#status { color:#777980; font-size:12px; }
        QLabel#welcomeTitle { font-size:28px; font-weight:600; color:#f0f0f2; }
        QLabel#welcomeSub { color:#96979e; font-size:13px; margin-top:5px; }
        QFrame#composer { background:#222327; border:1px solid #3a3b41; border-radius:17px; }
        QTextEdit#prompt { background:transparent; border:0; color:#f1f1f3; selection-background-color:#e75b14; font-size:14px; }
        QPushButton#sendButton { background:#f46a1b; color:#161719; border:0; border-radius:10px; font-size:22px; font-weight:700; padding:0; text-align:center; }
        QPushButton#sendButton:hover { background:#ff8136; }
        QTextBrowser#chatTranscript { border:0; background:#17181b; padding:22px 7%; font-size:14px; }
        QTextBrowser#chatTranscript a { color:#ff8845; }
        QPushButton#chatActions { background:transparent; border:0; padding:5px 4px; color:#85868d; font-size:18px; text-align:center; }
        QPushButton#chatActions:hover { background:#292a2f; color:#f0f0f2; }
        QFrame#thinking { background:transparent; }
        QFrame#thinkingRule { color:#393a40; background:#393a40; max-height:1px; }
        QLabel#thinkingLabel { color:#777980; font-size:12px; }
        QScrollBar:vertical { width:9px; background:transparent; margin:2px; }
        QScrollBar::handle:vertical { background:#393a40; border-radius:4px; min-height:26px; }
        QLineEdit, QComboBox { background:#202125; border:1px solid #414249; border-radius:7px; padding:8px; color:#eee; }
        """

    def _show_welcome(self):
        self.chat.setHtml("""
        <div style='margin-top:230px;text-align:center;color:#f0f0f2'>
          <div style='font-size:30px;font-weight:600'>What can I help you build?</div>
          <div style='font-size:14px;color:#96979e;margin-top:12px'>Ask a question, explore an idea, or work on code across any drive or folder (C:, D:, etc.).</div>
        </div>
        """)

    def _model_badge_text(self):
        alias = self.MODEL_LABELS.get(self.backend, self.model)
        return f"{alias} ({self.backend})"

    def _append_message(self, who, text):
        safe_text = html.escape(text).replace("\n", "<br>")
        if who == "You":
            self.chat.append(
                "<table width='100%' cellspacing='0' cellpadding='0'><tr><td width='24%'></td>"
                f"<td align='right'><div style='background:#292a2f;border:1px solid #393a40;border-radius:16px;"
                f"padding:11px 15px;color:#f0f0f2;font-size:14px;line-height:1.55'>{safe_text}</div></td></tr></table>"
            )
        else:
            self.chat.append(f"<div style='margin:20px 0 24px 0;font-size:14px;line-height:1.65;color:#e1e1e5'>{safe_text}</div>")
        QTimer.singleShot(25, self._smooth_scroll_to_bottom)

    def _smooth_scroll_to_bottom(self):
        bar = self.chat.verticalScrollBar()
        animation = QPropertyAnimation(bar, b"value", self)
        animation.setDuration(220)
        animation.setStartValue(bar.value())
        animation.setEndValue(bar.maximum())
        animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.scroll_animation = animation
        animation.start()

    def eventFilter(self, obj, event):
        if obj is self.prompt and event.type() == QEvent.Type.KeyPress:
            if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and not (event.modifiers() & Qt.KeyboardModifier.ShiftModifier):
                self.send()
                return True
        return super().eventFilter(obj, event)

    def _confirm_from_worker(self, prompt_text):
        done = threading.Event()
        result = [False]
        self.confirm_requested.emit(prompt_text, result, done)
        done.wait()
        return result[0]

    def _show_confirm_dialog(self, prompt_text, result, done):
        try:
            ans = QMessageBox.question(
                self,
                "Confirm Action",
                prompt_text,
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            result[0] = ans == QMessageBox.StandardButton.Yes
        finally:
            done.set()

    def open_settings(self):
        dialog = SettingsDialog(
            self, self.backend, self.model, self.key, self.workspace,
            self.auto_approve, self.allow_all_drives,
        )
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        backend = dialog.backend.currentText()
        key = dialog.key.text().strip()
        if backend in ("Gemini", "OpenAI", "NVIDIA") and not key:
            QMessageBox.warning(self, f"{backend} key required", f"Enter your {backend} API key in Settings.")
            return
        self.backend, self.model = backend, dialog.model.text().strip()
        self.key, self.workspace = key, dialog.folder.text().strip()
        self.auto_approve = dialog.auto_approve.isChecked()
        self.allow_all_drives = dialog.allow_all_drives.isChecked()
        self.agent.auto_approve = self.auto_approve
        self.agent.provider = self.backend.lower()
        self.agent.model = self.model
        self.agent.api_key = self.key if self.backend in ("Gemini", "OpenAI", "NVIDIA") else ""
        self.agent.save_config()
        core.ALLOW_ALL_DRIVES = self.allow_all_drives
        pathlib.Path(self.workspace).mkdir(parents=True, exist_ok=True)
        core.WORKSPACE = pathlib.Path(self.workspace).expanduser().resolve()
        self._save_ui_settings()
        self.model_badge.setText(self._model_badge_text())
        self.status.setText(f"{self.backend} · Ready")
        self.workspace_label.setText(f"Workspace: {self.workspace}")

    def new_chat(self):
        if self.is_generating:
            return
        self._create_chat()
        self.chat.clear()
        self._show_welcome()
        self.agent.history.clear()

        self._refresh_history_list()

    def _record_message(self, who, text):
        chat = self._active_chat()
        if chat is None:
            chat = self._create_chat()
        chat["messages"].append({"who": who, "content": text})
        if who == "You" and chat.get("title") == "New chat":
            title = " ".join(text.split())
            chat["title"] = title[:48] + ("…" if len(title) > 48 else "")
        chat["updated"] = time.time()
        self._save_chats()
        self._refresh_history_list()

    def _save_ui_settings(self):
        UI_CONFIG_FILE.write_text(json.dumps({
            "backend": self.backend,
            "model": self.model,
            "workspace": self.workspace,
            "auto_approve": self.auto_approve,
            "allow_all_drives": self.allow_all_drives,
        }, indent=2), encoding="utf-8")

    def _bubble(self, who, text):
        if who == "You" and not self.agent.history:
            self.chat.clear()
        self._append_message(who, text)
        self._record_message(who, text)

    def send(self):
        text = self.prompt.toPlainText().strip()
        if not text:
            return
        if self.backend in ("Gemini", "OpenAI", "NVIDIA") and not self.key:
            self.open_settings()
            return
        self.prompt.clear()
        self._bubble("You", text)
        self.agent.provider = self.backend.lower()
        self.agent.model = self.model
        self.agent.api_key = self.key if self.backend in ("Gemini", "OpenAI", "NVIDIA") else ""
        self.agent.auto_approve = self.auto_approve
        core.ALLOW_ALL_DRIVES = self.allow_all_drives
        core.WORKSPACE = pathlib.Path(self.workspace).expanduser().resolve()
        self.status.setText(f"{self.backend} · Ready")
        self.thinking.show()
        self.send_button.setEnabled(False)
        self.is_generating = True
        self._set_navigation_enabled(False)
        worker = ReplyWorker(self.agent, text)
        worker.signals.done.connect(self.reply)
        self.pool.start(worker)

    def reply(self, text):
        self._bubble("MOTION-OX", text)
        self.thinking.hide()
        self.status.setText(f"{self.backend} · Ready")
        self.send_button.setEnabled(True)
        self.is_generating = False
        self._set_navigation_enabled(True)


def start_app():
    app = QApplication(sys.argv)
    app.setApplicationName("Motion-Ox")
    window = MotionOxWindow()
    splash = Splash(window.show)
    splash.start()
    sys.exit(app.exec())


if __name__ == "__main__":
    start_app()

