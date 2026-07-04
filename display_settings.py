"""
display_settings.py — Windows API display settings control.
Handles resolution, refresh rate, orientation, and monitor positioning
using ctypes and pywin32 to call ChangeDisplaySettingsEx.
"""

import ctypes
import ctypes.wintypes as wintypes
from typing import List, Dict, Optional, Tuple

# --- Win32 constants ---
ENUM_CURRENT_SETTINGS  = -1
ENUM_REGISTRY_SETTINGS = -2
CDS_UPDATEREGISTRY     = 0x00000001
CDS_NORESET            = 0x20000000
CDS_SET_PRIMARY        = 0x00000010
CDS_RESET              = 0x40000000
DISP_CHANGE_SUCCESSFUL = 0

DM_PELSWIDTH    = 0x00080000
DM_PELSHEIGHT   = 0x00100000
DM_DISPLAYFREQUENCY = 0x00400000
DM_DISPLAYORIENTATION = 0x00000080
DM_POSITION     = 0x00000020

DMDO_DEFAULT    = 0   # 0° landscape
DMDO_90         = 1   # 90° portrait
DMDO_180        = 2   # 180° flipped landscape
DMDO_270        = 3   # 270° portrait flipped

ORIENTATION_MAP = {
    "Landscape":           DMDO_DEFAULT,
    "Portrait":            DMDO_90,
    "Landscape (flipped)": DMDO_180,
    "Portrait (flipped)":  DMDO_270,
}
ORIENTATION_REVERSE = {v: k for k, v in ORIENTATION_MAP.items()}


class POINTL(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]


class DEVMODE(ctypes.Structure):
    _fields_ = [
        ("dmDeviceName",       ctypes.c_wchar * 32),
        ("dmSpecVersion",      ctypes.c_ushort),
        ("dmDriverVersion",    ctypes.c_ushort),
        ("dmSize",             ctypes.c_ushort),
        ("dmDriverExtra",      ctypes.c_ushort),
        ("dmFields",           ctypes.c_ulong),
        ("dmPosition",         POINTL),
        ("dmDisplayOrientation", ctypes.c_ulong),
        ("dmDisplayFixedOutput", ctypes.c_ulong),
        ("dmColor",            ctypes.c_short),
        ("dmDuplex",           ctypes.c_short),
        ("dmYResolution",      ctypes.c_short),
        ("dmTTOption",         ctypes.c_short),
        ("dmCollate",          ctypes.c_short),
        ("dmFormName",         ctypes.c_wchar * 32),
        ("dmLogPixels",        ctypes.c_ushort),
        ("dmBitsPerPel",       ctypes.c_ulong),
        ("dmPelsWidth",        ctypes.c_ulong),
        ("dmPelsHeight",       ctypes.c_ulong),
        ("dmDisplayFlags",     ctypes.c_ulong),
        ("dmDisplayFrequency", ctypes.c_ulong),
        ("dmICMMethod",        ctypes.c_ulong),
        ("dmICMIntent",        ctypes.c_ulong),
        ("dmMediaType",        ctypes.c_ulong),
        ("dmDitherType",       ctypes.c_ulong),
        ("dmReserved1",        ctypes.c_ulong),
        ("dmReserved2",        ctypes.c_ulong),
        ("dmPanningWidth",     ctypes.c_ulong),
        ("dmPanningHeight",    ctypes.c_ulong),
    ]


user32 = ctypes.windll.user32
user32.SetProcessDPIAware()


def _get_active_device_names() -> list:
    """Return Windows device names for all active (attached) displays."""
    try:
        import win32api
        names = []
        i = 0
        while True:
            try:
                dev = win32api.EnumDisplayDevices(None, i, 0)
                if not dev.DeviceName:
                    break
                if dev.StateFlags & 0x1:  # ATTACHED_TO_DESKTOP
                    names.append(dev.DeviceName)
                i += 1
            except Exception:
                break
        return names
    except Exception:
        return [f"\\\\.\\DISPLAY{i + 1}" for i in range(4)]


def _get_device_name(monitor_index: int) -> str:
    """Return the Windows device name for logical monitor index."""
    names = _get_active_device_names()
    if monitor_index < len(names):
        return names[monitor_index]
    return f"\\\\.\\DISPLAY{monitor_index + 1}"


def get_all_monitors() -> List[Dict]:
    """
    Return list of dicts for every ACTIVE (attached-to-desktop) monitor.
    Logical index 0 = primary, 1 = first secondary, etc.
    Uses the same active-display enumeration as _get_device_name so indices match.
    """
    monitors = []
    device_names = _get_active_device_names()   # only active displays, in order
    for logical_idx, device_name in enumerate(device_names):
        try:
            dm = DEVMODE()
            dm.dmSize = ctypes.sizeof(DEVMODE)
            if not user32.EnumDisplaySettingsW(device_name, ENUM_CURRENT_SETTINGS, ctypes.byref(dm)):
                continue
            # Get friendly name via win32api
            friendly = device_name
            try:
                import win32api
                raw_i = 0
                while True:
                    try:
                        dev = win32api.EnumDisplayDevices(None, raw_i, 0)
                        if not dev.DeviceName:
                            break
                        if dev.DeviceName == device_name:
                            friendly = dev.DeviceString
                            break
                        raw_i += 1
                    except Exception:
                        break
            except Exception:
                pass
            monitors.append({
                "index":       logical_idx,      # logical index (0 = primary, 1 = secondary)
                "device_name": device_name,
                "friendly":    friendly,
                "width":       dm.dmPelsWidth,
                "height":      dm.dmPelsHeight,
                "refresh":     dm.dmDisplayFrequency,
                "orientation": ORIENTATION_REVERSE.get(dm.dmDisplayOrientation, "Landscape"),
                "position_x":  dm.dmPosition.x,
                "position_y":  dm.dmPosition.y,
                "bits":        dm.dmBitsPerPel,
                "is_primary":  dm.dmPosition.x == 0 and dm.dmPosition.y == 0,
            })
        except Exception as e:
            print(f"[DisplaySettings] Error reading monitor {device_name}: {e}")
    return monitors



def get_monitor_info(monitor_index: int) -> Optional[Dict]:
    """Return current settings for a specific monitor index."""
    monitors = get_all_monitors()
    for m in monitors:
        if m["index"] == monitor_index:
            return m
    return None


def get_supported_resolutions(monitor_index: int) -> List[Tuple[int, int]]:
    """Return all resolutions supported by the given monitor."""
    device_name = _get_device_name(monitor_index)
    resolutions = set()
    i = 0
    while True:
        dm = DEVMODE()
        dm.dmSize = ctypes.sizeof(DEVMODE)
        if not user32.EnumDisplaySettingsW(device_name, i, ctypes.byref(dm)):
            break
        resolutions.add((dm.dmPelsWidth, dm.dmPelsHeight))
        i += 1
    return sorted(resolutions, key=lambda r: r[0] * r[1], reverse=True)


def get_supported_refresh_rates(monitor_index: int, width: int, height: int) -> List[int]:
    """Return refresh rates available for a given resolution."""
    device_name = _get_device_name(monitor_index)
    rates = set()
    i = 0
    while True:
        dm = DEVMODE()
        dm.dmSize = ctypes.sizeof(DEVMODE)
        if not user32.EnumDisplaySettingsW(device_name, i, ctypes.byref(dm)):
            break
        if dm.dmPelsWidth == width and dm.dmPelsHeight == height:
            rates.add(dm.dmDisplayFrequency)
        i += 1
    return sorted(rates, reverse=True)


def set_resolution(monitor_index: int, width: int, height: int, refresh: int = 0) -> bool:
    """Change the resolution (and optionally refresh rate) of a monitor."""
    device_name = _get_device_name(monitor_index)
    dm = DEVMODE()
    dm.dmSize = ctypes.sizeof(DEVMODE)
    user32.EnumDisplaySettingsW(device_name, ENUM_CURRENT_SETTINGS, ctypes.byref(dm))

    dm.dmPelsWidth  = width
    dm.dmPelsHeight = height
    dm.dmFields     = DM_PELSWIDTH | DM_PELSHEIGHT
    if refresh > 0:
        dm.dmDisplayFrequency = refresh
        dm.dmFields |= DM_DISPLAYFREQUENCY

    result = user32.ChangeDisplaySettingsExW(device_name, ctypes.byref(dm), None, CDS_UPDATEREGISTRY, None)
    return result == DISP_CHANGE_SUCCESSFUL


def set_refresh_rate(monitor_index: int, refresh: int) -> bool:
    """Change the refresh rate of a monitor, keeping current resolution."""
    device_name = _get_device_name(monitor_index)
    dm = DEVMODE()
    dm.dmSize = ctypes.sizeof(DEVMODE)
    user32.EnumDisplaySettingsW(device_name, ENUM_CURRENT_SETTINGS, ctypes.byref(dm))
    dm.dmDisplayFrequency = refresh
    dm.dmFields = DM_DISPLAYFREQUENCY
    result = user32.ChangeDisplaySettingsExW(device_name, ctypes.byref(dm), None, CDS_UPDATEREGISTRY, None)
    return result == DISP_CHANGE_SUCCESSFUL


def set_orientation(monitor_index: int, orientation: str) -> bool:
    """Change the display orientation."""
    device_name = _get_device_name(monitor_index)
    dm = DEVMODE()
    dm.dmSize = ctypes.sizeof(DEVMODE)
    user32.EnumDisplaySettingsW(device_name, ENUM_CURRENT_SETTINGS, ctypes.byref(dm))
    
    current_orient = dm.dmDisplayOrientation
    new_orient = ORIENTATION_MAP.get(orientation, DMDO_DEFAULT)
    
    is_current_landscape = current_orient in (DMDO_DEFAULT, DMDO_180)
    is_new_landscape = new_orient in (DMDO_DEFAULT, DMDO_180)
    
    if is_current_landscape != is_new_landscape:
        # Windows requires resolution dimensions to be swapped when changing between portrait/landscape
        dm.dmPelsWidth, dm.dmPelsHeight = dm.dmPelsHeight, dm.dmPelsWidth
        dm.dmFields = DM_DISPLAYORIENTATION | DM_PELSWIDTH | DM_PELSHEIGHT
    else:
        dm.dmFields = DM_DISPLAYORIENTATION

    dm.dmDisplayOrientation = new_orient
    result = user32.ChangeDisplaySettingsExW(device_name, ctypes.byref(dm), None, CDS_UPDATEREGISTRY, None)
    return result == DISP_CHANGE_SUCCESSFUL


def set_monitor_position(monitor_index: int, x: int, y: int) -> bool:
    """Move a monitor to a specific virtual desktop position."""
    device_name = _get_device_name(monitor_index)
    dm = DEVMODE()
    dm.dmSize = ctypes.sizeof(DEVMODE)
    user32.EnumDisplaySettingsW(device_name, ENUM_CURRENT_SETTINGS, ctypes.byref(dm))
    dm.dmPosition.x = x
    dm.dmPosition.y = y
    dm.dmFields = DM_POSITION
    result = user32.ChangeDisplaySettingsExW(
        device_name, ctypes.byref(dm), None,
        CDS_UPDATEREGISTRY | CDS_NORESET, None
    )
    # Apply all pending changes
    user32.ChangeDisplaySettingsExW(None, None, None, 0, None)
    return result == DISP_CHANGE_SUCCESSFUL


def apply_quick_position(primary_index: int, secondary_index: int, arrangement: str) -> bool:
    """
    Arrange secondary monitor relative to primary with a named preset.
    arrangement: 'Extend Right' | 'Extend Left' | 'Extend Above' | 'Extend Below'
    """
    primary_info = get_monitor_info(primary_index)
    if not primary_info:
        return False

    pw = primary_info["width"]
    ph = primary_info["height"]

    position_map = {
        "Extend Right": (pw,  0),
        "Extend Left":  (-pw, 0),
        "Extend Above": (0,   -ph),
        "Extend Below": (0,    ph),
    }
    x, y = position_map.get(arrangement, (pw, 0))
    return set_monitor_position(secondary_index, x, y)
