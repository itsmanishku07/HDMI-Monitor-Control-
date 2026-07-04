"""
tray.py — System tray integration using pystray + Pillow.
Provides a tray icon with a quick-access menu.
"""

import threading
from typing import Callable, Optional

try:
    import pystray
    from pystray import MenuItem as item
    from PIL import Image, ImageDraw
    TRAY_AVAILABLE = True
except ImportError:
    TRAY_AVAILABLE = False


def _create_tray_icon_image(size: int = 64, color: str = "#00D4FF") -> "Image.Image":
    """Create a simple monitor icon as the tray image."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Monitor body
    body_margin = size // 8
    body_top    = size // 8
    body_bottom = int(size * 0.72)
    draw.rounded_rectangle(
        [body_margin, body_top, size - body_margin, body_bottom],
        radius=size // 12,
        fill=(30, 30, 40),
        outline=color,
        width=max(2, size // 20),
    )
    # Screen bezel inner
    bezel = size // 6
    draw.rectangle(
        [bezel + 2, body_top + 4, size - bezel - 2, body_bottom - 4],
        fill=color,
    )
    # Stand
    stand_w = size // 5
    stand_x = (size - stand_w) // 2
    draw.rectangle([stand_x, body_bottom, stand_x + stand_w, body_bottom + size // 10], fill=(60, 60, 70))
    draw.rectangle([size // 4, body_bottom + size // 10, size * 3 // 4, body_bottom + size // 8], fill=(60, 60, 70))

    return img


class TrayManager:
    """Manages the system tray icon and menu."""

    def __init__(
        self,
        show_window_fn: Callable,
        quit_fn: Callable,
        set_brightness_fn: Optional[Callable] = None,
        toggle_night_mode_fn: Optional[Callable] = None,
    ):
        self._show_window   = show_window_fn
        self._quit          = quit_fn
        self._set_brightness = set_brightness_fn
        self._toggle_night  = toggle_night_mode_fn
        self._icon: Optional["pystray.Icon"] = None
        self._thread: Optional[threading.Thread] = None

    def start(self):
        if not TRAY_AVAILABLE:
            print("[Tray] pystray/Pillow not available — tray disabled.")
            return

        image = _create_tray_icon_image(64)

        menu_items = [
            item("🖥️  Monitor Control Pro", self._show_window, default=True),
            pystray.Menu.SEPARATOR,
            item("Brightness 25%",  lambda: self._set_brightness(25)  if self._set_brightness else None),
            item("Brightness 50%",  lambda: self._set_brightness(50)  if self._set_brightness else None),
            item("Brightness 75%",  lambda: self._set_brightness(75)  if self._set_brightness else None),
            item("Brightness 100%", lambda: self._set_brightness(100) if self._set_brightness else None),
            pystray.Menu.SEPARATOR,
            item("🌙 Toggle Night Mode", lambda: self._toggle_night()  if self._toggle_night else None),
            pystray.Menu.SEPARATOR,
            item("❌ Quit", self._on_quit),
        ]

        self._icon = pystray.Icon(
            "MonitorControlPro",
            image,
            "Monitor Control Pro",
            menu=pystray.Menu(*menu_items),
        )
        self._thread = threading.Thread(target=self._icon.run, daemon=True)
        self._thread.start()
        print("[Tray] Tray icon started.")

    def _on_quit(self):
        self.stop()
        self._quit()

    def stop(self):
        if self._icon:
            self._icon.stop()

    def update_tooltip(self, text: str):
        if self._icon:
            self._icon.title = text
