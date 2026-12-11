from ctypes import POINTER, cast
import ctypes
from comtypes import CLSCTX_ALL, CoInitialize, CoUninitialize
import pyautogui
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

pyautogui.FAILSAFE = False


def _get_ep(device):
  if hasattr(device, "EndpointVolume"):
    return device.EndpointVolume
  iface = device.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
  return cast(iface, POINTER(IAudioEndpointVolume))


def get_audio_state():
  CoInitialize()
  try:
    ep = _get_ep(AudioUtilities.GetSpeakers())
    master_vol = round(ep.GetMasterVolumeLevelScalar() * 100)
    master_muted = bool(ep.GetMute())

    mic_muted = False
    try:
      mic = AudioUtilities.GetMicrophone()
      if mic:
        mic_muted = bool(_get_ep(mic).GetMute())
    except Exception:
      pass

    sessions_list = []
    seen = set()
    for s in AudioUtilities.GetAllSessions():
      if s.Process:
        name = s.Process.name()
        if name in seen:
          continue
        seen.add(name)
        vol = s.SimpleAudioVolume
        sessions_list.append({
            "name": name,
            "label": name.replace(".exe", "").capitalize(),
            "vol": round(vol.GetMasterVolume() * 100),
            "muted": bool(vol.GetMute()),
        })
    return {
        "type": "audio_state",
        "master_vol": master_vol,
        "master_muted": master_muted,
        "mic_muted": mic_muted,
        "sessions": sessions_list[:8],
    }
  except Exception:
    return {
        "type": "audio_state",
        "master_vol": 50,
        "master_muted": False,
        "mic_muted": False,
        "sessions": [],
    }
  finally:
    CoUninitialize()


def set_master_volume(val: int):
  CoInitialize()
  try:
    ep = _get_ep(AudioUtilities.GetSpeakers())
    ep.SetMasterVolumeLevelScalar(max(0.0, min(1.0, val / 100.0)), None)
  finally:
    CoUninitialize()


def toggle_master_mute():
  CoInitialize()
  try:
    ep = _get_ep(AudioUtilities.GetSpeakers())
    ep.SetMute(not bool(ep.GetMute()), None)
  finally:
    CoUninitialize()


def toggle_mic_mute():
  CoInitialize()
  try:
    mic = AudioUtilities.GetMicrophone()
    if mic:
      ep = _get_ep(mic)
      ep.SetMute(not bool(ep.GetMute()), None)
      return
  except Exception:
    pass
  finally:
    CoUninitialize()
  hwnd = ctypes.windll.user32.GetForegroundWindow()
  ctypes.windll.user32.SendMessageW(hwnd, 0x319, 0, 0x180000)


def set_app_volume(app_name: str, val: int):
  CoInitialize()
  try:
    for s in AudioUtilities.GetAllSessions():
      if s.Process and s.Process.name().lower() == app_name.lower():
        s.SimpleAudioVolume.SetMasterVolume(
            max(0.0, min(1.0, val / 100.0)), None
        )
  finally:
    CoUninitialize()


def toggle_app_mute(app_name: str):
  CoInitialize()
  try:
    for s in AudioUtilities.GetAllSessions():
      if s.Process and s.Process.name().lower() == app_name.lower():
        v = s.SimpleAudioVolume
        v.SetMute(not bool(v.GetMute()), None)
  finally:
    CoUninitialize()


def media_action(action: str):
  mapping = {
      "playpause": "playpause",
      "next": "nexttrack",
      "prev": "prevtrack",
  }
  if action in mapping:
    pyautogui.press(mapping[action])