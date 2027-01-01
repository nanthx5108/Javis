import os
import webbrowser
from datetime import datetime
from urllib.parse import quote_plus

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

APPS = {"notepad": "notepad.exe", "calculator": "calc.exe", "paint": "mspaint.exe"}


def open_app(name: str) -> str:
    """Open an app. name must be one of: notepad, calculator, paint."""
    if name not in APPS:
        return f"ไม่รู้จักโปรแกรม {name}"
    os.startfile(APPS[name])
    return f"เปิด {name} แล้ว"


def search_web(query: str) -> str:
    """Search the web in the default browser."""
    webbrowser.open("https://www.google.com/search?q=" + quote_plus(query))
    return "เปิดผลค้นหาแล้ว"


def get_time() -> str:
    """Get the current local date and time."""
    return datetime.now().strftime("%d/%m/%Y %H:%M")


client = genai.Client()
chat = client.chats.create(
    model="gemini-3.8-flash",
    config=types.GenerateContentConfig(
        system_instruction="คุณคือ Jarvis ผู้ช่วยส่วนตัว ตอบภาษาไทยสั้นๆ",
        tools=[open_app, search_web, get_time],
    ),
)

print("Jarvis พร้อมแล้ว (พิมพ์ exit เพื่อออก)")
while True:
    text = input("คุณ: ").strip()
    if text.lower() == "exit":
        break
    if not text:
        continue
    try:
        print("Jarvis:", chat.send_message(text).text)
    except Exception as e:
        print("ผิดพลาด:", e)

import sys

from PyQt6.QtWidgets import QApplication

from ui.window import JarvisWindow

app = QApplication(sys.argv)
window = JarvisWindow()
window.show()
sys.exit(app.exec())