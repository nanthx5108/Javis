from PyQt6.QtWidgets import (
    QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QTextEdit, QVBoxLayout, QWidget,
)

STYLE = """
QWidget { background: #0b1220; color: #e2e8f0; font-size: 15px; }
QTextEdit, QLineEdit { background: #111a2e; border: 1px solid #1e3a5f; border-radius: 8px; padding: 8px; }
QPushButton { background: #0e7490; border-radius: 8px; padding: 9px 16px; }
QPushButton:checked { background: #b91c1c; }
"""


class JarvisWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Jarvis")
        self.resize(520, 640)
        self.setStyleSheet(STYLE)

        self.status = QLabel("● พร้อม")
        self.chat = QTextEdit(readOnly=True)
        self.input = QLineEdit(placeholderText="พิมพ์ข้อความ...")
        self.send_button = QPushButton("ส่ง")
        self.mic_button = QPushButton("🎤 กดเพื่อพูด")
        self.mic_button.setCheckable(True)

        row = QHBoxLayout()
        row.addWidget(self.input)
        row.addWidget(self.send_button)

        layout = QVBoxLayout(self)
        layout.addWidget(self.status)
        layout.addWidget(self.chat)
        layout.addLayout(row)
        layout.addWidget(self.mic_button)

        self.send_button.clicked.connect(self.send_text)
        self.input.returnPressed.connect(self.send_text)
        self.mic_button.toggled.connect(self.toggle_mic)

    def send_text(self):
        text = self.input.text().strip()
        if not text:
            return
        self.chat.append(f"คุณ: {text}")
        self.input.clear()

    def toggle_mic(self, on: bool):
        self.status.setText("● กำลังฟัง" if on else "● พร้อม")
        self.mic_button.setText("⏹ หยุด" if on else "🎤 กดเพื่อพูด")