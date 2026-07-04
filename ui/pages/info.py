"""
ui/pages/info.py — Monitor information page.
Displays detected monitor metadata, current display settings, and connection info.
"""

import customtkinter as ctk
from ui.widgets.card import Card
import display_settings as ds


class InfoPage(ctk.CTkScrollableFrame):

    ACCENT = "#00D4FF"
    BG     = "#0D1117"

    def __init__(self, master, app_state, **kwargs):
        kwargs.setdefault("fg_color", self.BG)
        kwargs.setdefault("scrollbar_button_color", "#30363D")
        super().__init__(master, **kwargs)
        self._state = app_state
        self._build()

    def _build(self):
        ctk.CTkLabel(
            self, text="Monitor Information",
            font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"),
            text_color="#E6EDF3",
        ).pack(anchor="w", padx=20, pady=(20, 0))
        ctk.CTkLabel(
            self, text="Detailed information about all connected displays",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color="#8B949E",
        ).pack(anchor="w", padx=20, pady=(2, 16))

        # Refresh button
        refresh_btn = ctk.CTkButton(
            self, text="🔄  Refresh",
            fg_color="#21262D", hover_color="#0D2D35",
            border_color=self.ACCENT, border_width=1,
            text_color=self.ACCENT,
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            corner_radius=10, height=38, width=140,
            command=self._refresh_info,
        )
        refresh_btn.pack(anchor="w", padx=20, pady=(0, 16))

        # Container for dynamically built monitor cards
        self._monitors_container = ctk.CTkFrame(self, fg_color="transparent")
        self._monitors_container.pack(fill="x", padx=0, pady=0)

        # DDC/CI info
        mc = self._state.get("monitor_controller")
        ddc_card = Card(self, title="DDC/CI Status")
        ddc_card.pack(fill="x", padx=20, pady=(0, 12))

        if mc and mc.available:
            self._info_row(ddc_card, "DDC/CI", "✅  Connected", "#3FB950")
            self._info_row(ddc_card, "Monitor Name", mc.monitor_name, self.ACCENT)
            supported = [hex(v) for v in getattr(mc, '_supported_vcps', set())]
            self._info_row(ddc_card, "Supported VCP Codes", ", ".join(supported) or "None", "#8B949E")
        else:
            self._info_row(ddc_card, "DDC/CI", "❌  Not Available", "#F85149")
            self._info_row(ddc_card, "Tip", "Enable DDC/CI in monitor OSD → Settings → DDC/CI", "#FF8C42")

        ctk.CTkFrame(ddc_card, fg_color="transparent", height=8).pack()

        # System info
        sys_card = Card(self, title="System")
        sys_card.pack(fill="x", padx=20, pady=(0, 20))

        import platform, sys as _sys
        self._info_row(sys_card, "OS", platform.system() + " " + platform.release(), "#C9D1D9")
        self._info_row(sys_card, "Python", _sys.version.split()[0], "#C9D1D9")
        self._info_row(sys_card, "App Version", "1.0.0", self.ACCENT)
        ctk.CTkFrame(sys_card, fg_color="transparent", height=8).pack()

        # Load monitor cards
        self._load_monitors()

    def _load_monitors(self):
        # Clear existing
        for w in self._monitors_container.winfo_children():
            w.destroy()

        monitors = ds.get_all_monitors()
        for mon in monitors:
            self._build_monitor_card(mon)

    def _build_monitor_card(self, mon: dict):
        idx        = mon["index"]
        target_idx = self._state.get("settings", {}).get("target_monitor_index", 1)
        is_target  = idx == target_idx
        label      = mon.get("friendly", f"Display {idx + 1}")
        title      = f"{'🎯  ' if is_target else '💻  '}Display {idx + 1}"
        if is_target:
            title += "  (Secondary — Acer)"
        border_color = self.ACCENT if is_target else "#30363D"

        card = ctk.CTkFrame(
            self._monitors_container,
            fg_color="#161B22",
            corner_radius=12,
            border_color=border_color,
            border_width=2 if is_target else 1,
        )
        card.pack(fill="x", padx=20, pady=(0, 12))

        ctk.CTkLabel(
            card, text=title,
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=self.ACCENT if is_target else "#8B949E",
        ).pack(anchor="w", padx=14, pady=(12, 4))

        rows = [
            ("Model",        label),
            ("Resolution",   f"{mon['width']} × {mon['height']}"),
            ("Refresh Rate", f"{mon['refresh']} Hz"),
            ("Orientation",  mon["orientation"]),
            ("Position",     f"({mon['position_x']}, {mon['position_y']})"),
            ("Color Depth",  f"{mon['bits']} bit"),
            ("Primary",      "Yes" if mon["is_primary"] else "No"),
        ]
        for key, val in rows:
            self._info_row(card, key, str(val), "#C9D1D9")

        ctk.CTkFrame(card, fg_color="transparent", height=8).pack()

    def _info_row(self, parent, key: str, value: str, value_color: str = "#C9D1D9"):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", padx=14, pady=2)
        ctk.CTkLabel(
            row, text=key,
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color="#8B949E",
            width=130, anchor="w",
        ).pack(side="left")
        ctk.CTkLabel(
            row, text=value,
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=value_color,
            anchor="w",
        ).pack(side="left")

    def _refresh_info(self):
        self._load_monitors()
