"""
night_mode.py — Blue light filter and night mode via Windows gamma ramp.
Uses ctypes/GDI32 directly.
Finds the correct display device name by matching the monitorcontrol index
to the actual Windows DISPLAY enumeration (they can differ on hybrid GPU systems).
"""

import ctypes
import ctypes.wintypes as wintypes

gdi32  = ctypes.windll.gdi32
user32 = ctypes.windll.user32


class GammaRamp(ctypes.Structure):
    """Three 256-entry WORD arrays for R, G, B gamma ramp channels."""
    _fields_ = [
        ("red",   ctypes.c_ushort * 256),
        ("green", ctypes.c_ushort * 256),
        ("blue",  ctypes.c_ushort * 256),
    ]


def _get_active_display_names() -> list:
    """
    Return list of Windows device names for active (attached) displays,
    in the order they appear to the OS — e.g. ['\\\\.\\DISPLAY1', '\\\\.\\DISPLAY5'].
    Uses win32api.EnumDisplayDevices with the ATTACHED_TO_DESKTOP flag.
    """
    try:
        import win32api
        names = []
        i = 0
        while True:
            try:
                dev = win32api.EnumDisplayDevices(None, i, 0)
                if not dev.DeviceName:
                    break
                # Flag 0x1 = DISPLAY_DEVICE_ATTACHED_TO_DESKTOP
                if dev.StateFlags & 0x1:
                    names.append(dev.DeviceName)
                i += 1
            except Exception:
                break
        return names
    except Exception:
        # Fallback: assume sequential DISPLAY1, DISPLAY2, ...
        return [f"\\\\.\\DISPLAY{i + 1}" for i in range(4)]


def _device_name_for_index(monitor_index: int) -> str:
    """
    Map a logical monitor index (0 = primary, 1 = secondary, etc.) to
    the Windows device name of that active display.
    """
    names = _get_active_display_names()
    if monitor_index < len(names):
        return names[monitor_index]
    # Absolute fallback
    return f"\\\\.\\DISPLAY{monitor_index + 1}"


# ── Gamma ramp builders ──────────────────────────────────────────────────────

def _build_night_ramp(intensity: int) -> GammaRamp:
    t = intensity / 100.0
    ramp = GammaRamp()
    for i in range(256):
        val = min(65535, i * 257)
        ramp.red[i]   = val
        ramp.green[i] = min(65535, int(val * (1.0 - 0.15 * t)))
        ramp.blue[i]  = min(65535, int(val * (1.0 - 0.60 * t)))
    return ramp


def _build_default_ramp() -> GammaRamp:
    ramp = GammaRamp()
    for i in range(256):
        val = min(65535, i * 257)
        ramp.red[i] = ramp.green[i] = ramp.blue[i] = val
    return ramp


def _build_colour_temp_ramp(preset: str) -> GammaRamp:
    presets = {
        "Warm":   (1.00, 0.85, 0.50),
        "Normal": (1.00, 1.00, 1.00),
        "Cool":   (0.90, 0.95, 1.00),
        "sRGB":   (1.00, 1.00, 1.00),
    }
    r, g, b = presets.get(preset, (1.0, 1.0, 1.0))
    ramp = GammaRamp()
    for i in range(256):
        base = min(65535, i * 257)
        ramp.red[i]   = min(65535, int(base * r))
        ramp.green[i] = min(65535, int(base * g))
        ramp.blue[i]  = min(65535, int(base * b))
    return ramp


# ── DC helpers ────────────────────────────────────────────────────────────────

def _apply_ramp(monitor_index: int, ramp: GammaRamp) -> bool:
    """Apply a gamma ramp to the correct Windows display device."""
    device_name = _device_name_for_index(monitor_index)
    dc = None
    try:
        # CreateDCW(lpszDriver, lpszDevice, lpszOutput, lpInitData)
        dc = gdi32.CreateDCW(device_name, device_name, None, None)
        if not dc:
            print(f"[NightMode] CreateDCW failed for {device_name}")
            return False
        result = gdi32.SetDeviceGammaRamp(dc, ctypes.byref(ramp))
        if not result:
            print(f"[NightMode] SetDeviceGammaRamp failed (monitor may not support gamma) for {device_name}")
        return bool(result)
    except Exception as e:
        print(f"[NightMode] Error applying gamma ramp to {device_name}: {e}")
        return False
    finally:
        if dc:
            gdi32.DeleteDC(dc)


# ── Controller ────────────────────────────────────────────────────────────────

class NightModeController:
    """Manages night mode and eye care gamma adjustments."""

    def __init__(self, monitor_index: int = 1):
        self.monitor_index = monitor_index
        self._night_enabled = False
        self._intensity = 40
        # Log which device we'll target
        name = _device_name_for_index(monitor_index)
        print(f"[NightMode] Targeting display: {name}")

    def enable_night_mode(self, intensity: int = 40) -> bool:
        self._intensity = max(0, min(100, intensity))
        ramp = _build_night_ramp(self._intensity)
        result = _apply_ramp(self.monitor_index, ramp)
        if result:
            self._night_enabled = True
        return result

    def disable_night_mode(self) -> bool:
        ramp = _build_default_ramp()
        result = _apply_ramp(self.monitor_index, ramp)
        if result:
            self._night_enabled = False
        return result

    def enable_eye_care(self) -> bool:
        return self.enable_night_mode(intensity=30)

    def set_intensity(self, intensity: int) -> bool:
        if self._night_enabled:
            return self.enable_night_mode(intensity)
        return False

    def apply_color_temperature_gamma(self, preset: str) -> bool:
        ramp = _build_colour_temp_ramp(preset)
        return _apply_ramp(self.monitor_index, ramp)

    @property
    def is_night_mode_on(self) -> bool:
        return self._night_enabled

    @property
    def intensity(self) -> int:
        return self._intensity
