import csv
import subprocess
import threading
import time
import psutil

try:
  import pynvml

  pynvml.nvmlInit()
  HAS_NVML = True
except Exception:
  HAS_NVML = False


class SystemMonitor:

  def __init__(self):
    self.gpu_usage = 0.0
    self.gpu_temp = None
    self._last_net = psutil.net_io_counters()
    self._last_time = time.time()
    threading.Thread(target=self._gpu_loop, daemon=True).start()

  def _gpu_loop(self):
    while True:
      if HAS_NVML:
        try:
          handle = pynvml.nvmlDeviceGetHandleByIndex(0)
          util = pynvml.nvmlDeviceGetUtilizationRates(handle)
          self.gpu_usage = float(util.gpu)
          self.gpu_temp = pynvml.nvmlDeviceGetTemperature(
              handle, pynvml.NVML_TEMPERATURE_GPU
          )
          time.sleep(1.5)
          continue
        except Exception:
          pass
      try:
        out = subprocess.check_output(
            [
                "typeperf",
                r"\GPU Engine(*engtype_3D)\Utilization Percentage",
                "-sc",
                "1",
            ],
            stderr=subprocess.DEVNULL,
            text=True,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        lines = [
            l.strip() for l in out.splitlines() if l.strip() and '"' in l
        ]
        if len(lines) >= 2:
          row = next(csv.reader([lines[-1]]))
          vals = []
          for cell in row[1:]:
            try:
              vals.append(float(cell.replace(",", ".")))
            except ValueError:
              pass
          self.gpu_usage = round(min(100.0, sum(vals)), 1)
      except Exception:
        pass
      time.sleep(2)

  def get_stats(self):
    now = time.time()
    net = psutil.net_io_counters()
    dt = max(0.1, now - self._last_time)
    dl_mb = round((net.bytes_recv - self._last_net.bytes_recv) / dt / 1048576, 2)
    ul_mb = round((net.bytes_sent - self._last_net.bytes_sent) / dt / 1048576, 2)
    self._last_net = net
    self._last_time = now

    disks = []
    for part in psutil.disk_partitions():
      if "fixed" in part.opts.lower() or part.fstype:
        try:
          u = psutil.disk_usage(part.mountpoint)
          disks.append({"mount": part.device.rstrip("\\"), "percent": u.percent})
        except Exception:
          pass

    return {
        "type": "stats",
        "cpu": psutil.cpu_percent(interval=None),
        "ram": psutil.virtual_memory().percent,
        "gpu": self.gpu_usage,
        "gpu_temp": self.gpu_temp,
        "net_dl": dl_mb,
        "net_ul": ul_mb,
        "disks": disks[:3],
    }