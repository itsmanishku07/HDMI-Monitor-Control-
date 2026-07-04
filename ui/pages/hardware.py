"""
ui/pages/hardware.py — DDC/CI hardware controls page.
Full brightness, contrast, sharpness, color temperature, input source, and power.
"""

import customtkinter as ctk
from ui.widgets.card import Card
from ui.widgets.slider_row import SliderRow


COLOR_TEMPS = ["Warm", "Normal", "Cool", "sRGB"]
INPUT_SOURCES = ["HDMI 1", "HDMI 2", "DisplayPort", "VGA"]


class HardwarePage(ctk.CTkScrollableFrame):

    ACCENT  = "#00D4FF"
    BG      = "#0D1117"

    def __init__(self, master, app_state, **kwargs):
        kwargs.setdefault("fg_color", self.BG)
        kwargs.setdefault("scrollbar_button_color", "#30363D")
        super().__init__(master, **kwargs)
        self._state = app_state
        self._build()

    def _build(self):
        # Title
        self._make_title("Hardware Controls", "DDC/CI monitor controls via HDMI")

        mc = self._state.get("monitor_controller")
        ddc_ok = mc is not None and mc.available

        if not ddc_ok:
            self._make_warning()

        # ── Luminance Controls ────────────────────────────────────────────
        lum_card = Card(self, title="Luminance & Contrast")
        lum_card.pack(fill="x", padx=24, pady=(0, 16))

        br_val = 70
        if ddc_ok:
            v = mc.get_brightness()
            if v is not None: br_val = v

        self._brightness = SliderRow(
            lum_card, "Brightness", 0, 100, br_val, "%", "☀️",
            command=lambda v: mc.set_brightness(int(v)) if ddc_ok else None,
            disabled=not ddc_ok,
        )
        self._brightness.pack(fill="x", padx=16, pady=(8, 4))

        con_val = 50
        if ddc_ok:
            v = mc.get_contrast()
            if v is not None: con_val = v

        self._contrast = SliderRow(
            lum_card, "Contrast", 0, 100, con_val, "%", "◑",
            command=lambda v: mc.set_contrast(int(v)) if ddc_ok else None,
            disabled=not ddc_ok,
        )
        self._contrast.pack(fill="x", padx=16, pady=(4, 16))

        # ── Color Temperature ─────────────────────────────────────────────
        color_card = Card(self, title="Color Temperature")
        color_card.pack(fill="x", padx=24, pady=(0, 16))

        ctk.CTkLabel(
            color_card,
            text="Select a color temperature preset for the display.",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color="#8B949E",
        ).pack(anchor="w", padx=16, pady=(8, 12))

        temp_btn_frame = ctk.CTkFrame(color_card, fg_color="transparent")
        temp_btn_frame.pack(fill="x", padx=16, pady=(0, 16))

        temp_colors = {
            "Warm":   ("#FF8C42", "#3D2510"),
            "Normal": ("#00D4FF", "#0D2D35"),
            "Cool":   ("#74B9FF", "#1A2540"),
            "sRGB":   ("#A8D8A8", "#1A3020"),
        }
        temp_emojis = {"Warm": "🌅", "Normal": "⚪", "Cool": "❄️", "sRGB": "🎨"}

        self._temp_buttons = {}
        for preset in COLOR_TEMPS:
            fg, hover = temp_colors[preset]
            btn = ctk.CTkButton(
                temp_btn_frame,
                text=f"{temp_emojis[preset]}  {preset}",
                fg_color="#1C2128",  # softer dark background
                hover_color=hover,
                border_color="#30363D",
                border_width=1,
                text_color=fg,
                font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                corner_radius=12,
                height=44,
                state="normal" if ddc_ok else "disabled",
                command=lambda p=preset: self._set_color_temp(p),
            )
            btn.pack(side="left", padx=(0, 10), expand=True, fill="x")
            self._temp_buttons[preset] = btn

        # ── Input Source ──────────────────────────────────────────────────
        input_card = Card(self, title="Input Source")
        input_card.pack(fill="x", padx=24, pady=(0, 16))

        input_frame = ctk.CTkFrame(input_card, fg_color="transparent")
        input_frame.pack(fill="x", padx=16, pady=16)

        ctk.CTkLabel(
            input_frame,
            text="Active Input:",
            font=ctk.CTkFont(family="Segoe UI", size=14),
            text_color="#E6EDF3",
        ).pack(side="left", padx=(0, 16))

        self._input_menu = ctk.CTkOptionMenu(
            input_frame,
            values=INPUT_SOURCES,
            fg_color="#1C2128",
            button_color="#21262D",
            button_hover_color="#30363D",
            dropdown_fg_color="#161B22",
            text_color="#E6EDF3",
            font=ctk.CTkFont(family="Segoe UI", size=14),
            width=180,
            height=36,
            corner_radius=8,
            state="normal" if ddc_ok else "disabled",
            command=self._set_input_source,
        )
        self._input_menu.pack(side="left")

        # ── Power Control ─────────────────────────────────────────────────
        power_card = Card(self, title="Power Management")
        power_card.pack(fill="x", padx=24, pady=(0, 32))

        power_frame = ctk.CTkFrame(power_card, fg_color="transparent")
        power_frame.pack(fill="x", padx=16, pady=16)

        ctk.CTkButton(
            power_frame,
            text="⏻  Turn Monitor Off",
            fg_color="#1C2128",
            hover_color="#3D1515",
            border_color="#F85149",
            border_width=1,
            text_color="#F85149",
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            corner_radius=12,
            height=46,
            state="normal" if ddc_ok else "disabled",
            command=lambda: mc.turn_off() if ddc_ok else None,
        ).pack(side="left", padx=(0, 16))

        ctk.CTkButton(
            power_frame,
            text="⏼  Turn Monitor On",
            fg_color="#1C2128",
            hover_color="#1A3020",
            border_color="#3FB950",
            border_width=1,
            text_color="#3FB950",
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            corner_radius=12,
            height=46,
            state="normal" if ddc_ok else "disabled",
            command=lambda: mc.turn_on() if ddc_ok else None,
        ).pack(side="left")

    def _make_title(self, title, subtitle):
        ctk.CTkLabel(
            self, text=title,
            font=ctk.CTkFont(family="Segoe UI", size=26, weight="bold"),
            text_color="#FFFFFF",
        ).pack(anchor="w", padx=24, pady=(24, 0))
        ctk.CTkLabel(
            self, text=subtitle,
            font=ctk.CTkFont(family="Segoe UI", size=14),
            text_color="#8B949E",
        ).pack(anchor="w", padx=24, pady=(4, 24))

    def _make_warning(self):
        warn = ctk.CTkFrame(self, fg_color="#2D1B00", corner_radius=12, border_color="#FF8C42", border_width=1)
        warn.pack(fill="x", padx=24, pady=(0, 24))
        ctk.CTkLabel(
            warn,
            text="⚠️  DDC/CI not available — Enable it in your monitor's OSD menu.\n"
                 "    Hardware controls are disabled until the connection is established.",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color="#FF8C42",
            justify="left",
        ).pack(padx=16, pady=16, anchor="w")

    def _set_color_temp(self, preset: str):
        mc = self._state.get("monitor_controller")
        nm = self._state.get("night_mode")
        if mc:
            mc.set_color_temperature(preset)
        if nm:
            nm.apply_color_temperature_gamma(preset)
        # Highlight the selected button
        colors = {"Warm": "#FF8C42", "Normal": "#00D4FF", "Cool": "#74B9FF", "sRGB": "#A8D8A8"}
        for p, btn in self._temp_buttons.items():
            if p == preset:
                # Show selection with full accent color
                selected_bg = {"Warm": "#3D2510", "Normal": "#0D2D35", "Cool": "#1A2540", "sRGB": "#1A3020"}
                btn.configure(fg_color=selected_bg[preset], border_color=colors[preset])
            else:
                btn.configure(fg_color="#1C2128", border_color="#30363D")

    def _set_input_source(self, source: str):
        mc = self._state.get("monitor_controller")
        if mc:
            mc.set_input_source(source)
