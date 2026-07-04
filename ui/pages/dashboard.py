"""
ui/pages/dashboard.py — Quick controls overview dashboard page.
"""

import customtkinter as ctk
from ui.widgets.card import Card
from ui.widgets.slider_row import SliderRow


class DashboardPage(ctk.CTkScrollableFrame):

    ACCENT   = "#00D4FF"
    BG       = "#0D1117"
    CARD_BG  = "#161B22"

    def __init__(self, master, app_state, **kwargs):
        kwargs.setdefault("fg_color", self.BG)
        kwargs.setdefault("scrollbar_button_color", "#30363D")
        super().__init__(master, **kwargs)
        self._state = app_state
        self._build()

    def _build(self):
        # ── Title ────────────────────────────────────────────────────────
        title_frame = ctk.CTkFrame(self, fg_color="transparent")
        title_frame.pack(fill="x", padx=24, pady=(24, 8))

        ctk.CTkLabel(
            title_frame,
            text="Dashboard",
            font=ctk.CTkFont(family="Segoe UI", size=26, weight="bold"),
            text_color="#FFFFFF",
        ).pack(side="left")

        # Monitor status badge
        mc = self._state.get("monitor_controller")
        status = "🟢  Connected" if (mc and mc.available) else "🔴  DDC/CI Unavailable"
        status_color = "#3FB950" if (mc and mc.available) else "#F85149"
        self._status_badge = ctk.CTkLabel(
            title_frame,
            text=status,
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            text_color=status_color,
            fg_color="#1C2128",
            corner_radius=10,
        )
        self._status_badge.pack(side="right", padx=4, pady=4)

        ctk.CTkLabel(
            self,
            text="Quick access to your most-used monitor controls",
            font=ctk.CTkFont(family="Segoe UI", size=14),
            text_color="#8B949E",
        ).pack(anchor="w", padx=24, pady=(0, 24))

        # ── Quick Stats Row ──────────────────────────────────────────────
        stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        stats_frame.pack(fill="x", padx=24, pady=(0, 16))
        stats_frame.columnconfigure((0, 1, 2, 3), weight=1)

        stats = self._get_quick_stats()
        icons = ["☀️", "◑", "🖥️", "🔄"]
        labels = ["Brightness", "Contrast", "Resolution", "Refresh Rate"]

        for i, (label, icon, val) in enumerate(zip(labels, icons, stats)):
            self._make_stat_card(stats_frame, icon, label, val, col=i)

        # ── Brightness Quick Control ─────────────────────────────────────
        bright_card = Card(self, title="Brightness")
        bright_card.pack(fill="x", padx=24, pady=(0, 16))

        mc = self._state.get("monitor_controller")
        current_brightness = 70
        if mc and mc.available:
            val = mc.get_brightness()
            if val is not None:
                current_brightness = val

        self._brightness_slider = SliderRow(
            bright_card,
            label="Brightness",
            from_=0, to=100,
            initial=current_brightness,
            unit="%",
            icon="☀️",
            command=self._on_brightness,
        )
        self._brightness_slider.pack(fill="x", padx=16, pady=(12, 16))

        # ── Presets Quick Access ─────────────────────────────────────────
        preset_card = Card(self, title="Quick Presets")
        preset_card.pack(fill="x", padx=24, pady=(0, 16))

        btn_frame = ctk.CTkFrame(preset_card, fg_color="transparent")
        btn_frame.pack(fill="x", padx=16, pady=16)

        preset_hover = {
            "Gaming":  ("#3D2015", "#FF6B35"),
            "Movie":   ("#2D1545", "#A855F7"),
            "Work":    ("#1A3020", "#3FB950"),
            "Default": ("#0D2D35", "#00D4FF"),
        }
        presets = [
            ("🎮  Gaming",  "Gaming"),
            ("🎬  Movie",   "Movie"),
            ("💼  Work",    "Work"),
            ("⭐  Default", "Default"),
        ]
        for text, name in presets:
            bg, fg = preset_hover[name]
            btn = ctk.CTkButton(
                btn_frame,
                text=text,
                fg_color="#1C2128",
                hover_color=bg,
                border_color="#30363D",
                border_width=1,
                text_color=fg,
                font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                corner_radius=12,
                height=44,
                command=lambda n=name: self._apply_preset(n),
            )
            btn.pack(side="left", padx=(0, 10), expand=True, fill="x")

        # ── Night Mode Toggle ────────────────────────────────────────────
        night_card = Card(self, title="Quick Toggles")
        night_card.pack(fill="x", padx=24, pady=(0, 32))

        toggle_frame = ctk.CTkFrame(night_card, fg_color="transparent")
        toggle_frame.pack(fill="x", padx=16, pady=16)

        nm = self._state.get("night_mode")
        self._night_var = ctk.BooleanVar(value=nm.is_night_mode_on if nm else False)
        self._night_switch = ctk.CTkSwitch(
            toggle_frame,
            text="🌙  Night Mode  (Blue Light Filter)",
            variable=self._night_var,
            onvalue=True, offvalue=False,
            font=ctk.CTkFont(family="Segoe UI", size=14),
            text_color="#E6EDF3",
            progress_color=self.ACCENT,
            command=self._toggle_night,
        )
        self._night_switch.pack(side="left", padx=(0, 32))

        ec = self._state.get("settings", {}).get("eye_care_enabled", False)
        self._eyecare_var = ctk.BooleanVar(value=ec)
        self._eyecare_switch = ctk.CTkSwitch(
            toggle_frame,
            text="👁️  Eye Care Mode",
            variable=self._eyecare_var,
            onvalue=True, offvalue=False,
            font=ctk.CTkFont(family="Segoe UI", size=14),
            text_color="#E6EDF3",
            progress_color="#3FB950",
            command=self._toggle_eyecare,
        )
        self._eyecare_switch.pack(side="left")

    def _get_quick_stats(self):
        mc  = self._state.get("monitor_controller")
        ds  = self._state.get("display_info", {})
        br  = "—"
        con = "—"
        res = f"{ds.get('width','—')}×{ds.get('height','—')}" if ds else "—"
        ref = f"{ds.get('refresh','—')} Hz" if ds else "—"
        if mc and mc.available:
            v = mc.get_brightness()
            if v is not None: br = f"{v}%"
            v2 = mc.get_contrast()
            if v2 is not None: con = f"{v2}%"
        return [br, con, res, ref]

    def _make_stat_card(self, parent, icon, label, value, col):
        card = ctk.CTkFrame(parent, fg_color="#1C2128", corner_radius=12, border_color="#30363D", border_width=1)
        card.grid(row=0, column=col, padx=(0, 12) if col < 3 else 0, sticky="ew")
        ctk.CTkLabel(card, text=icon, font=ctk.CTkFont(size=24)).pack(pady=(16, 4))
        ctk.CTkLabel(card, text=value, font=ctk.CTkFont(family="Consolas", size=20, weight="bold"), text_color=self.ACCENT).pack()
        ctk.CTkLabel(card, text=label, font=ctk.CTkFont(family="Segoe UI", size=12), text_color="#8B949E").pack(pady=(0, 16))

    def _on_brightness(self, value: float):
        mc = self._state.get("monitor_controller")
        if mc:
            mc.set_brightness(int(value))

    def _apply_preset(self, name: str):
        settings = self._state.get("settings", {})
        presets  = settings.get("presets", {})
        preset   = presets.get(name, {})
        mc       = self._state.get("monitor_controller")
        nm       = self._state.get("night_mode")
        if mc and preset:
            if "brightness" in preset:
                mc.set_brightness(preset["brightness"])
                self._brightness_slider.set(preset["brightness"])
            if "contrast" in preset:
                mc.set_contrast(preset["contrast"])
            if "color_temp" in preset:
                mc.set_color_temperature(preset["color_temp"])
                if nm:
                    nm.apply_color_temperature_gamma(preset["color_temp"])

    def _toggle_night(self):
        nm = self._state.get("night_mode")
        if not nm:
            return
        if self._night_var.get():
            nm.enable_night_mode(intensity=40)
        else:
            nm.disable_night_mode()

    def _toggle_eyecare(self):
        nm = self._state.get("night_mode")
        if not nm:
            return
        if self._eyecare_var.get():
            nm.enable_eye_care()
            self._night_var.set(True)
        else:
            nm.disable_night_mode()

    def refresh(self):
        """Refresh stat values (called when switching to this page)."""
        pass
