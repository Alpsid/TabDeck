import os
import socket
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import scrolledtext
import webbrowser

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN_PY = os.path.join(BASE_DIR, "pc_server", "main.py")
STARTUP_DIR = os.path.join(
    os.environ.get("APPDATA", ""),
    r"Microsoft\Windows\Start Menu\Programs\Startup",
)
STARTUP_BAT = os.path.join(STARTUP_DIR, "TabDeck_AutoStart.bat")


def get_local_ip():
  try:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.connect(("8.8.8.8", 80))
    ip = s.getsockname()[0]
    s.close()
    return ip
  except Exception:
    return "127.0.0.1"


class ModernBtn(tk.Button):

  def __init__(self, master, bg_color, hover_color, **kwargs):
    super().__init__(
        master,
        bg=bg_color,
        activebackground=hover_color,
        fg="white",
        activeforeground="white",
        border=0,
        cursor="hand2",
        **kwargs,
    )
    self.default_bg = bg_color
    self.hover_bg = hover_color
    self.bind("<Enter>", lambda e: self.config(bg=self.hover_bg))
    self.bind("<Leave>", lambda e: self.config(bg=self.default_bg))

  def set_colors(self, bg_color, hover_color):
    self.default_bg = bg_color
    self.hover_bg = hover_color
    self.config(bg=bg_color, activebackground=hover_color)


class TabDeckGUI:

  def __init__(self, root):
    self.root = root
    self.root.title("TabDeck PC Kontrol Merkezi")
    self.root.geometry("580x500")
    self.root.configure(bg="#0f172a")
    self.root.resizable(False, False)
    self.server_proc = None
    self.ip = get_local_ip()

    # ÜST BAŞLIK ÇUBUĞU
    header = tk.Frame(root, bg="#1e293b", height=56)
    header.pack(fill="x")
    header.pack_propagate(False)

    tk.Label(
        header,
        text="⚡ TabDeck",
        font=("Segoe UI", 15, "bold"),
        bg="#1e293b",
        fg="#38bdf8",
    ).pack(side="left", padx=18)

    self.status_pill = tk.Label(
        header,
        text="● DURDURULDU",
        font=("Segoe UI", 9, "bold"),
        bg="#3f1d28",
        fg="#f87171",
        padx=10,
        pady=4,
    )
    self.status_pill.pack(side="right", padx=18)

    # BAĞLANTI KARTLARI (YAN YANA)
    cards = tk.Frame(root, bg="#0f172a")
    cards.pack(fill="x", padx=18, pady=(14, 8))
    cards.columnconfigure(0, weight=1)
    cards.columnconfigure(1, weight=1)

    wifi_card = tk.Frame(
        cards, bg="#1e293b", highlightbackground="#334155", highlightthickness=1
    )
    wifi_card.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
    tk.Label(
        wifi_card,
        text="📶 Wi-Fi Bağlantısı",
        font=("Segoe UI", 9, "bold"),
        bg="#1e293b",
        fg="#94a3b8",
    ).pack(anchor="w", padx=12, pady=(8, 2))
    tk.Label(
        wifi_card,
        text=f"http://{self.ip}:8000",
        font=("Consolas", 10, "bold"),
        bg="#1e293b",
        fg="#f8fafc",
    ).pack(anchor="w", padx=12)
    ModernBtn(
        wifi_card,
        "#334155",
        "#475569",
        text="📋 Adresi Kopyala",
        font=("Segoe UI", 8, "bold"),
        pady=4,
        command=self.copy_wifi,
    ).pack(fill="x", padx=12, pady=8)

    usb_card = tk.Frame(
        cards, bg="#1e293b", highlightbackground="#334155", highlightthickness=1
    )
    usb_card.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
    tk.Label(
        usb_card,
        text="🔌 USB Kablo (ADB)",
        font=("Segoe UI", 9, "bold"),
        bg="#1e293b",
        fg="#94a3b8",
    ).pack(anchor="w", padx=12, pady=(8, 2))
    tk.Label(
        usb_card,
        text="http://localhost:8000",
        font=("Consolas", 10, "bold"),
        bg="#1e293b",
        fg="#f8fafc",
    ).pack(anchor="w", padx=12)
    ModernBtn(
        usb_card,
        "#0284c7",
        "#0369a1",
        text="🔗 USB (ADB) Bağla",
        font=("Segoe UI", 8, "bold"),
        pady=4,
        command=self.run_adb,
    ).pack(fill="x", padx=12, pady=8)

    # KONTROL BUTONLARI
    ctrl = tk.Frame(root, bg="#0f172a")
    ctrl.pack(fill="x", padx=18, pady=6)
    ctrl.columnconfigure((0, 1, 2), weight=1)

    self.toggle_btn = ModernBtn(
        ctrl,
        "#16a34a",
        "#15803d",
        text="▶ Başlat",
        font=("Segoe UI", 10, "bold"),
        pady=8,
        command=self.toggle_server,
    )
    self.toggle_btn.grid(row=0, column=0, sticky="ew", padx=(0, 5))

    self.startup_btn = ModernBtn(
        ctrl,
        "#334155",
        "#475569",
        text="",
        font=("Segoe UI", 9, "bold"),
        pady=9,
        command=self.toggle_startup,
    )
    self.startup_btn.grid(row=0, column=1, sticky="ew", padx=5)
    self.update_startup_btn()

    ModernBtn(
        ctrl,
        "#7c3aed",
        "#6d28d9",
        text="🌐 PC'de Önizle",
        font=("Segoe UI", 9, "bold"),
        pady=9,
        command=lambda: webbrowser.open("http://localhost:8000"),
    ).grid(row=0, column=2, sticky="ew", padx=(5, 0))

    # KONSOL / LOG ALANI
    log_head = tk.Frame(root, bg="#0f172a")
    log_head.pack(fill="x", padx=18, pady=(8, 2))
    tk.Label(
        log_head,
        text="Sistem Günlüğü",
        font=("Segoe UI", 9, "bold"),
        bg="#0f172a",
        fg="#94a3b8",
    ).pack(side="left")
    ModernBtn(
        log_head,
        "#1e293b",
        "#334155",
        text="Temizle",
        font=("Segoe UI", 8),
        padx=8,
        pady=2,
        command=lambda: self.log_box.delete("1.0", tk.END),
    ).pack(side="right")

    self.log_box = scrolledtext.ScrolledText(
        root,
        height=10,
        bg="#020617",
        fg="#cbd5e1",
        font=("Consolas", 9),
        border=0,
        highlightbackground="#1e293b",
        highlightthickness=1,
    )
    self.log_box.pack(fill="both", expand=True, padx=18, pady=(0, 16))

    self.root.protocol("WM_DELETE_WINDOW", self.on_close)
    self.start_server()

  def copy_wifi(self):
    self.root.clipboard_clear()
    self.root.clipboard_append(f"http://{self.ip}:8000")
    self.log(f"📋 Kopyalandı: http://{self.ip}:8000")

  def log(self, text):
    self.log_box.insert(tk.END, text + "\n")
    self.log_box.see(tk.END)

  def toggle_server(self):
    if self.server_proc:
      self.stop_server()
    else:
      self.start_server()

  def start_server(self):
    if self.server_proc:
      return
    self.run_adb(silent=True)
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    self.server_proc = subprocess.Popen(
        [sys.executable, MAIN_PY],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    self.status_pill.config(
        text="● ÇALIŞIYOR (8000)", bg="#14532d", fg="#4ade80"
    )
    self.toggle_btn.config(text="⏹ Durdur")
    self.toggle_btn.set_colors("#dc2626", "#b91c1c")
    self.log("🚀 TabDeck Sunucusu başlatıldı.")
    threading.Thread(target=self.read_logs, daemon=True).start()

  def read_logs(self):
    proc = self.server_proc
    if not proc or not proc.stdout:
      return
    for line in proc.stdout:
      line = line.strip()
      if line:
        self.root.after(0, self.log, line)

  def stop_server(self):
    if self.server_proc:
      self.server_proc.terminate()
      self.server_proc = None
    self.status_pill.config(text="● DURDURULDU", bg="#3f1d28", fg="#f87171")
    self.toggle_btn.config(text="▶ Başlat")
    self.toggle_btn.set_colors("#16a34a", "#15803d")
    self.log("⏹ Sunucu durduruldu.")

  def run_adb(self, silent=False):
    local_adb = os.path.join(BASE_DIR, "adb", "adb.exe")
    adb_cmd = local_adb if os.path.exists(local_adb) else "adb"
    try:
      res = subprocess.run(
          [adb_cmd, "reverse", "tcp:8000", "tcp:8000"],
          capture_output=True,
          text=True,
          timeout=3,
          creationflags=subprocess.CREATE_NO_WINDOW,
      )
      if res.returncode == 0:
        self.log("🔌 USB (ADB) bağlantısı kuruldu!")
      elif not silent:
        self.log("⚠️ ADB cihazı bulunamadı (USB Hata Ayıklama açık mı?)")
    except Exception:
      if not silent:
        self.log("⚠️ 'adb.exe' bulunamadı.")

  def update_startup_btn(self):
    if os.path.exists(STARTUP_BAT):
      self.startup_btn.config(text="✅ Başlangıç: AÇIK")
      self.startup_btn.set_colors("#0284c7", "#0369a1")
    else:
      self.startup_btn.config(text="⬜ Başlangıç: KAPALI")
      self.startup_btn.set_colors("#334155", "#475569")

  def toggle_startup(self):
    if os.path.exists(STARTUP_BAT):
      os.remove(STARTUP_BAT)
      self.log("🗑️ Windows başlangıcından kaldırıldı.")
    else:
      pyw = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
      if not os.path.exists(pyw):
        pyw = sys.executable
      gui_path = os.path.abspath(__file__)
      with open(STARTUP_BAT, "w", encoding="utf-8") as f:
        f.write(
            f'@echo off\ncd /d "{BASE_DIR}"\nstart "" "{pyw}" "{gui_path}"\n'
        )
      self.log("✅ Windows başlangıcına eklendi!")
    self.update_startup_btn()

  def on_close(self):
    self.stop_server()
    self.root.destroy()


if __name__ == "__main__":
  root = tk.Tk()
  TabDeckGUI(root)
  root.mainloop()