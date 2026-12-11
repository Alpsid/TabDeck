import asyncio
import json
import os
import socket
from audio_controller import (
    get_audio_state,
    media_action,
    set_app_volume,
    set_master_volume,
    toggle_app_mute,
    toggle_master_mute,
    toggle_mic_mute,
)
from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from system_stats import SystemMonitor
from tools import (
    clipboard_history,
    list_directory,
    run_action,
    scan_installed_apps,
    start_clipboard_watcher,
)
import uvicorn

app = FastAPI(title="TabDeck v4.0")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UI_DIR = os.path.join(BASE_DIR, "tablet_ui")
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
os.makedirs(DATA_DIR, exist_ok=True)
LAYOUT_FILE = os.path.join(DATA_DIR, "user_layout.json")


@app.middleware("http")
async def no_cache_middleware(request: Request, call_next):
  response = await call_next(request)
  response.headers["Cache-Control"] = (
      "no-store, no-cache, must-revalidate, max-age=0"
  )
  response.headers["Pragma"] = "no-cache"
  return response


app.mount("/static", StaticFiles(directory=UI_DIR), name="static")

monitor = SystemMonitor()
start_clipboard_watcher()

DEFAULT_LAYOUT = {
    "version": 5,
    "cols": 8,
    "rows": 3,
    "pages": [
        {
            "id": "p1",
            "name": "Ana Kontrol",
            "widgets": [
                {
                    "id": "w1",
                    "type": "sys_monitor",
                    "title": "Sistem",
                    "x": 1,
                    "y": 1,
                    "w": 2,
                    "h": 2,
                    "color": "#1f6feb",
                },
                {
                    "id": "w2",
                    "type": "net_disk",
                    "title": "İnternet",
                    "x": 1,
                    "y": 3,
                    "w": 2,
                    "h": 1,
                    "color": "#238636",
                },
                {
                    "id": "w3",
                    "type": "media_player",
                    "title": "Medya Kontrol",
                    "x": 3,
                    "y": 1,
                    "w": 3,
                    "h": 1,
                    "color": "#8957e5",
                },
                {
                    "id": "w4",
                    "type": "button",
                    "title": "Masaüstü",
                    "icon": "🖥️",
                    "kind": "hotkey",
                    "target": "win+d",
                    "x": 3,
                    "y": 2,
                    "w": 1,
                    "h": 1,
                    "color": "#30363d",
                },
                {
                    "id": "w5",
                    "type": "clock",
                    "title": "Saat",
                    "x": 4,
                    "y": 2,
                    "w": 1,
                    "h": 1,
                    "color": "#21262d",
                },
                {
                    "id": "w6",
                    "type": "button",
                    "title": "Görev Yön.",
                    "icon": "📊",
                    "kind": "hotkey",
                    "target": "ctrl+shift+esc",
                    "x": 3,
                    "y": 3,
                    "w": 1,
                    "h": 1,
                    "color": "#30363d",
                },
                {
                    "id": "w7",
                    "type": "button",
                    "title": "PC Kilitle",
                    "icon": "🔒",
                    "kind": "power",
                    "target": "lock",
                    "x": 4,
                    "y": 3,
                    "w": 1,
                    "h": 1,
                    "color": "#da3633",
                },
                {
                    "id": "w8",
                    "type": "master_vol",
                    "title": "Ana Ses",
                    "x": 5,
                    "y": 2,
                    "w": 1,
                    "h": 2,
                    "color": "#58a6ff",
                },
                {
                    "id": "w9",
                    "type": "disk_widget",
                    "title": "Diskler",
                    "x": 6,
                    "y": 1,
                    "w": 2,
                    "h": 1,
                    "color": "#1f6feb",
                },
                {
                    "id": "w10",
                    "type": "button",
                    "title": "Ekran Al",
                    "icon": "📸",
                    "kind": "hotkey",
                    "target": "win+shift+s",
                    "x": 8,
                    "y": 1,
                    "w": 1,
                    "h": 1,
                    "color": "#8957e5",
                },
                {
                    "id": "w11",
                    "type": "button",
                    "title": "Dosyalar",
                    "icon": "📁",
                    "kind": "app",
                    "target": "explorer.exe",
                    "x": 6,
                    "y": 2,
                    "w": 1,
                    "h": 1,
                    "color": "#d29922",
                },
                {
                    "id": "w12",
                    "type": "button",
                    "title": "Tarayıcı",
                    "icon": "🌐",
                    "kind": "url",
                    "target": "https://www.google.com",
                    "x": 7,
                    "y": 2,
                    "w": 1,
                    "h": 1,
                    "color": "#1f6feb",
                },
                {
                    "id": "w13",
                    "type": "button",
                    "title": "Pano (Win+V)",
                    "icon": "📋",
                    "kind": "hotkey",
                    "target": "win+v",
                    "x": 8,
                    "y": 2,
                    "w": 1,
                    "h": 1,
                    "color": "#30363d",
                },
                {
                    "id": "w14",
                    "type": "button",
                    "title": "Kopyala",
                    "icon": "📄",
                    "kind": "hotkey",
                    "target": "ctrl+c",
                    "x": 6,
                    "y": 3,
                    "w": 1,
                    "h": 1,
                    "color": "#30363d",
                },
                {
                    "id": "w15",
                    "type": "button",
                    "title": "Yapıştır",
                    "icon": "📌",
                    "kind": "hotkey",
                    "target": "ctrl+v",
                    "x": 7,
                    "y": 3,
                    "w": 1,
                    "h": 1,
                    "color": "#30363d",
                },
                {
                    "id": "w16",
                    "type": "button",
                    "title": "Ekran Kapat",
                    "icon": "🖤",
                    "kind": "power",
                    "target": "monitor_off",
                    "x": 8,
                    "y": 3,
                    "w": 1,
                    "h": 1,
                    "color": "#30363d",
                },
            ],
        },
        {
            "id": "p2",
            "name": "Ses Stüdyosu",
            "widgets": [
                {
                    "id": "w20",
                    "type": "app_mixer",
                    "title": "Uygulama Ses Karıştırıcı",
                    "x": 1,
                    "y": 1,
                    "w": 4,
                    "h": 3,
                    "color": "#1f6feb",
                },
                {
                    "id": "w21",
                    "type": "master_vol",
                    "title": "Ana Ses",
                    "x": 5,
                    "y": 1,
                    "w": 1,
                    "h": 3,
                    "color": "#58a6ff",
                },
                {
                    "id": "w22",
                    "type": "mic_mute",
                    "title": "Mikrofon",
                    "x": 6,
                    "y": 1,
                    "w": 1,
                    "h": 1,
                    "color": "#f85149",
                },
                {
                    "id": "w23",
                    "type": "master_mute",
                    "title": "Sesi Sustur",
                    "x": 7,
                    "y": 1,
                    "w": 1,
                    "h": 1,
                    "color": "#d29922",
                },
                {
                    "id": "w24",
                    "type": "button",
                    "title": "Ses Ayarı",
                    "icon": "🎧",
                    "kind": "app",
                    "target": "ms-settings:sound",
                    "x": 8,
                    "y": 1,
                    "w": 1,
                    "h": 1,
                    "color": "#30363d",
                },
                {
                    "id": "w25",
                    "type": "button",
                    "title": "Ses +",
                    "icon": "🔼",
                    "kind": "vol_step",
                    "target": "1",
                    "x": 6,
                    "y": 2,
                    "w": 1,
                    "h": 1,
                    "color": "#1f6feb",
                },
                {
                    "id": "w26",
                    "type": "button",
                    "title": "Ses -",
                    "icon": "🔽",
                    "kind": "vol_step",
                    "target": "-1",
                    "x": 7,
                    "y": 2,
                    "w": 1,
                    "h": 1,
                    "color": "#1f6feb",
                },
                {
                    "id": "w27",
                    "type": "button",
                    "title": "Ses %50",
                    "icon": "🎚️",
                    "kind": "vol_set",
                    "target": "50",
                    "x": 8,
                    "y": 2,
                    "w": 1,
                    "h": 1,
                    "color": "#238636",
                },
                {
                    "id": "w28",
                    "type": "media_player",
                    "title": "Medya Kontrol",
                    "x": 6,
                    "y": 3,
                    "w": 3,
                    "h": 1,
                    "color": "#8957e5",
                },
            ],
        },
        {
            "id": "p3",
            "name": "Araçlar & Güç",
            "widgets": [
                {
                    "id": "w30",
                    "type": "date_clock",
                    "title": "Saat & Tarih",
                    "x": 1,
                    "y": 1,
                    "w": 2,
                    "h": 1,
                    "color": "#21262d",
                },
                {
                    "id": "w31",
                    "type": "pomodoro",
                    "title": "Pomodoro",
                    "x": 1,
                    "y": 2,
                    "w": 2,
                    "h": 1,
                    "color": "#da3633",
                },
                {
                    "id": "w32",
                    "type": "stopwatch",
                    "title": "Kronometre",
                    "x": 1,
                    "y": 3,
                    "w": 2,
                    "h": 1,
                    "color": "#1f6feb",
                },
                {
                    "id": "w33",
                    "type": "disk_widget",
                    "title": "Diskler",
                    "x": 3,
                    "y": 1,
                    "w": 2,
                    "h": 1,
                    "color": "#238636",
                },
                {
                    "id": "w34",
                    "type": "button",
                    "title": "Yeni Masaüstü",
                    "icon": "🆕",
                    "kind": "hotkey",
                    "target": "ctrl+win+d",
                    "x": 3,
                    "y": 2,
                    "w": 1,
                    "h": 1,
                    "color": "#30363d",
                },
                {
                    "id": "w35",
                    "type": "button",
                    "title": "Tam Ekran",
                    "icon": "⬜",
                    "kind": "hotkey",
                    "target": "win+up",
                    "x": 4,
                    "y": 2,
                    "w": 1,
                    "h": 1,
                    "color": "#30363d",
                },
                {
                    "id": "w36",
                    "type": "button",
                    "title": "Sol Masaüstü",
                    "icon": "◀️",
                    "kind": "hotkey",
                    "target": "ctrl+win+left",
                    "x": 3,
                    "y": 3,
                    "w": 1,
                    "h": 1,
                    "color": "#30363d",
                },
                {
                    "id": "w37",
                    "type": "button",
                    "title": "Sağ Masaüstü",
                    "icon": "▶️",
                    "kind": "hotkey",
                    "target": "ctrl+win+right",
                    "x": 4,
                    "y": 3,
                    "w": 1,
                    "h": 1,
                    "color": "#30363d",
                },
                {
                    "id": "w38",
                    "type": "button",
                    "title": "Kes",
                    "icon": "✂️",
                    "kind": "hotkey",
                    "target": "ctrl+x",
                    "x": 5,
                    "y": 1,
                    "w": 1,
                    "h": 1,
                    "color": "#30363d",
                },
                {
                    "id": "w39",
                    "type": "button",
                    "title": "Geri Al",
                    "icon": "↩️",
                    "kind": "hotkey",
                    "target": "ctrl+z",
                    "x": 6,
                    "y": 1,
                    "w": 1,
                    "h": 1,
                    "color": "#30363d",
                },
                {
                    "id": "w40",
                    "type": "button",
                    "title": "Kaydet",
                    "icon": "💾",
                    "kind": "hotkey",
                    "target": "ctrl+s",
                    "x": 5,
                    "y": 2,
                    "w": 1,
                    "h": 1,
                    "color": "#238636",
                },
                {
                    "id": "w41",
                    "type": "button",
                    "title": "Alt+Tab",
                    "icon": "🔀",
                    "kind": "hotkey",
                    "target": "alt+tab",
                    "x": 6,
                    "y": 2,
                    "w": 1,
                    "h": 1,
                    "color": "#1f6feb",
                },
                {
                    "id": "w42",
                    "type": "button",
                    "title": "YouTube",
                    "icon": "▶️",
                    "kind": "url",
                    "target": "https://www.youtube.com",
                    "x": 5,
                    "y": 3,
                    "w": 1,
                    "h": 1,
                    "color": "#da3633",
                },
                {
                    "id": "w43",
                    "type": "button",
                    "title": "ChatGPT",
                    "icon": "🤖",
                    "kind": "url",
                    "target": "https://chatgpt.com",
                    "x": 6,
                    "y": 3,
                    "w": 1,
                    "h": 1,
                    "color": "#10a37f",
                },
                {
                    "id": "w44",
                    "type": "button",
                    "title": "PC Kilitle",
                    "icon": "🔒",
                    "kind": "power",
                    "target": "lock",
                    "x": 7,
                    "y": 1,
                    "w": 1,
                    "h": 1,
                    "color": "#da3633",
                },
                {
                    "id": "w45",
                    "type": "button",
                    "title": "Ekran Kapat",
                    "icon": "🖤",
                    "kind": "power",
                    "target": "monitor_off",
                    "x": 8,
                    "y": 1,
                    "w": 1,
                    "h": 1,
                    "color": "#30363d",
                },
                {
                    "id": "w46",
                    "type": "button",
                    "title": "Uyku Modu",
                    "icon": "💤",
                    "kind": "power",
                    "target": "sleep",
                    "x": 7,
                    "y": 2,
                    "w": 1,
                    "h": 1,
                    "color": "#8957e5",
                },
                {
                    "id": "w47",
                    "type": "button",
                    "title": "Yeniden Başlat",
                    "icon": "🔄",
                    "kind": "power",
                    "target": "restart",
                    "x": 8,
                    "y": 2,
                    "w": 1,
                    "h": 1,
                    "color": "#d29922",
                },
                {
                    "id": "w48",
                    "type": "button",
                    "title": "Arama Aç",
                    "icon": "🔍",
                    "kind": "hotkey",
                    "target": "win+s",
                    "x": 7,
                    "y": 3,
                    "w": 1,
                    "h": 1,
                    "color": "#30363d",
                },
                {
                    "id": "w49",
                    "type": "button",
                    "title": "Ayarlar",
                    "icon": "⚙️",
                    "kind": "app",
                    "target": "ms-settings:",
                    "x": 8,
                    "y": 3,
                    "w": 1,
                    "h": 1,
                    "color": "#30363d",
                },
            ],
        },
    ],
}


def load_layout():
  if os.path.exists(LAYOUT_FILE):
    try:
      with open(LAYOUT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
        if data.get("version") == 5:
          return data
    except Exception:
      pass
  save_layout(DEFAULT_LAYOUT)
  return DEFAULT_LAYOUT


def save_layout(data):
  data["version"] = 5
  with open(LAYOUT_FILE, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)


@app.get("/")
async def index():
  return FileResponse(os.path.join(UI_DIR, "index.html"))


@app.websocket("/ws")
async def ws_endpoint(websocket: WebSocket):
  await websocket.accept()
  await websocket.send_text(
      json.dumps(
          {"type": "init", "layout": load_layout(), "pc_name": socket.gethostname()},
          ensure_ascii=False,
      )
  )

  async def push_loop():
    try:
      while True:
        stats = await asyncio.to_thread(monitor.get_stats)
        audio = await asyncio.to_thread(get_audio_state)
        await websocket.send_text(json.dumps(stats))
        await websocket.send_text(json.dumps(audio, ensure_ascii=False))
        await asyncio.sleep(1.5)
    except Exception:
      pass

  task = asyncio.create_task(push_loop())

  try:
    while True:
      raw = await websocket.receive_text()
      msg = json.loads(raw)
      t = msg.get("type")

      if t == "set_master_vol":
        await asyncio.to_thread(set_master_volume, int(msg["value"]))
      elif t == "toggle_master_mute":
        await asyncio.to_thread(toggle_master_mute)
        audio = await asyncio.to_thread(get_audio_state)
        await websocket.send_text(json.dumps(audio, ensure_ascii=False))
      elif t == "toggle_mic_mute":
        await asyncio.to_thread(toggle_mic_mute)
        audio = await asyncio.to_thread(get_audio_state)
        await websocket.send_text(json.dumps(audio, ensure_ascii=False))
      elif t == "set_app_vol":
        await asyncio.to_thread(set_app_volume, msg["app"], int(msg["value"]))
      elif t == "toggle_app_mute":
        await asyncio.to_thread(toggle_app_mute, msg["app"])
        audio = await asyncio.to_thread(get_audio_state)
        await websocket.send_text(json.dumps(audio, ensure_ascii=False))
      elif t == "media":
        await asyncio.to_thread(media_action, msg["action"])
      elif t == "action":
        if msg["kind"] == "vol_set":
          await asyncio.to_thread(set_master_volume, int(msg["target"]))
          audio = await asyncio.to_thread(get_audio_state)
          await websocket.send_text(json.dumps(audio, ensure_ascii=False))
        else:
          await asyncio.to_thread(run_action, msg["kind"], msg["target"])
      elif t == "get_apps":
        apps = await asyncio.to_thread(scan_installed_apps)
        await websocket.send_text(
            json.dumps({"type": "apps_list", "apps": apps}, ensure_ascii=False)
        )
      elif t == "get_files":
        data = await asyncio.to_thread(list_directory, msg.get("path", ""))
        await websocket.send_text(
            json.dumps({"type": "files_list", **data}, ensure_ascii=False)
        )
      elif t == "open_file":
        await asyncio.to_thread(run_action, "app", msg["path"])
      elif t == "save_layout":
        save_layout(msg["layout"])
      elif t == "reset_layout":
        save_layout(DEFAULT_LAYOUT)
        await websocket.send_text(
            json.dumps(
                {"type": "init", "layout": DEFAULT_LAYOUT}, ensure_ascii=False
            )
        )
  except WebSocketDisconnect:
    pass
  finally:
    task.cancel()


if __name__ == "__main__":
  uvicorn.run(app, host="0.0.0.0", port=8000)