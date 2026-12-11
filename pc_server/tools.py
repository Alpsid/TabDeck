import ctypes
import json
import os
import subprocess
import threading
import time
import webbrowser
import psutil
import pyautogui
import pyperclip

clipboard_history = []


def start_clipboard_watcher():
  def loop():
    last_val = ""
    while True:
      try:
        val = pyperclip.paste()
        if val and isinstance(val, str) and val != last_val:
          last_val = val
          if val in clipboard_history:
            clipboard_history.remove(val)
          clipboard_history.insert(0, val[:500])
          if len(clipboard_history) > 20:
            clipboard_history.pop()
      except Exception:
        pass
      time.sleep(1.2)

  threading.Thread(target=loop, daemon=True).start()


def scan_installed_apps():
  apps = []
  seen = set()

  # 1. Windows 10/11 Get-StartApps (Mağaza uygulamaları + Kurulu tüm programlar)
  try:
    cmd = "[Console]::OutputEncoding = [System.Text.Encoding]::UTF8; Get-StartApps | Select-Object Name, AppID | ConvertTo-Json -Compress"
    out = subprocess.check_output(
        ["powershell", "-NoProfile", "-Command", cmd],
        stderr=subprocess.DEVNULL,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=6,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    data = json.loads(out)
    if isinstance(data, dict):
      data = [data]
    for item in data:
      name = (item.get("Name") or "").strip()
      appid = (item.get("AppID") or "").strip()
      low = name.lower()
      if (
          not name
          or not appid
          or name in seen
          or any(
              x in low
              for x in ["uninstall", "kaldır", "help", "readme", "website"]
          )
      ):
        continue
      seen.add(name)
      apps.append({"name": name, "path": f"appsfolder:{appid}"})
  except Exception:
    pass

  # 2. Masaüstü ve Başlat Menüsü kısayollarını (.lnk / .url) da ekle
  extra_paths = [
      os.path.join(os.path.expanduser("~"), "Desktop"),
      os.path.join(
          os.environ.get("PROGRAMDATA", r"C:\ProgramData"),
          r"Microsoft\Windows\Start Menu\Programs",
      ),
      os.path.join(
          os.environ.get("APPDATA", ""),
          r"Microsoft\Windows\Start Menu\Programs",
      ),
  ]
  for base in extra_paths:
    if not os.path.exists(base):
      continue
    for root, _, files in os.walk(base):
      for f in files:
        if f.lower().endswith((".lnk", ".url")):
          name = os.path.splitext(f)[0]
          low = name.lower()
          if (
              name in seen
              or any(
                  x in low for x in ["uninstall", "kaldır", "help", "readme"]
              )
          ):
            continue
          seen.add(name)
          apps.append({"name": name, "path": os.path.join(root, f)})

  return sorted(apps, key=lambda x: x["name"].lower())


def list_directory(path: str = ""):
  if not path:
    items = []
    home = os.path.expanduser("~")
    for label, sub in [
        ("Masaüstü", "Desktop"),
        ("İndirilenler", "Downloads"),
        ("Belgeler", "Documents"),
    ]:
      p = os.path.join(home, sub)
      if os.path.exists(p):
        items.append({"name": f"⭐ {label}", "path": p, "is_dir": True})
    for part in psutil.disk_partitions():
      items.append({
          "name": f"💽 Disk ({part.device})",
          "path": part.mountpoint,
          "is_dir": True,
      })
    return {"path": "Bilgisayarım", "items": items}

  items = []
  try:
    parent = os.path.dirname(path.rstrip("\\/"))
    if parent and parent != path:
      items.append({"name": "⬅️ Üst Klasör", "path": parent, "is_dir": True})
    with os.scandir(path) as it:
      entries = sorted(it, key=lambda e: (not e.is_dir(), e.name.lower()))
      for e in entries[:60]:
        if e.name.startswith(".") or e.name.startswith("$"):
          continue
        items.append({"name": e.name, "path": e.path, "is_dir": e.is_dir()})
  except Exception:
    pass
  return {"path": path, "items": items}


def run_action(kind: str, target: str):
  try:
    if kind == "app":
      if target.startswith("appsfolder:"):
        appid = target[len("appsfolder:") :]
        subprocess.Popen(["explorer.exe", f"shell:AppsFolder\\{appid}"])
      else:
        os.startfile(target)
    elif kind == "url":
      webbrowser.open(target)
    elif kind == "hotkey":
      keys = [k.strip() for k in target.split("+")]
      pyautogui.hotkey(*keys)
    elif kind == "snippet":
      pyperclip.copy(target)
      pyautogui.hotkey("ctrl", "v")
    elif kind == "media":
      pyautogui.press(target)
    elif kind == "vol_step":
      pyautogui.press("volumeup" if int(target) > 0 else "volumedown", presses=2)
    elif kind == "power":
      if target == "lock":
        ctypes.windll.user32.LockWorkStation()
      elif target == "monitor_off":
        ctypes.windll.user32.SendMessageW(0xFFFF, 0x0112, 0xF170, 2)
      elif target == "sleep":
        subprocess.run(["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"])
      elif target == "restart":
        subprocess.run(["shutdown", "/r", "/t", "3"])
      elif target == "shutdown":
        subprocess.run(["shutdown", "/s", "/t", "3"])
  except Exception as e:
    print(f"Aksiyon hatası: {e}")