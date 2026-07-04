"""
ui/pages/nightmode.py — Night mode and eye care page.
Blue light filter with intensity control and gamma presets.
"""

import customtkinter as ctk
from ui.widgets.card import Card
from ui.widgets.slider_row import SliderRow


class NightModePage(ctk.CTkScrollableFrame):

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
            self, text="Night Mode & Eye Care",
            font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"),
            text_color="#E6EDF3",
        ).pack(anchor="w", padx=20, pady=(20, 0))
        ctk.CTkLabel(
            self, text="Reduce blue light and protect your eyes during late-night sessions",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color="#8B949E",
        ).pack(anchor="w", padx=20, pady=(2, 16))

        nm = self._state.get("night_mode")

        # ── Night Mode Toggle Card ────────────────────────────────────────
        toggle_card = Card(self, title="Night Mode")
        toggle_card.pack(fill="x", padx=20, pady=(0, 12))

        toggle_row = ctk.CTkFrame(toggle_card, fg_color="transparent")
        toggle_row.pack(fill="x", padx=14, pady=14)

        # Big moon icon
        ctk.CTkLabel(
            toggle_row, text="🌙",
            font=ctk.CTkFont(size=40),
        ).pack(side="left", padx=(0, 16))

        info_frame = ctk.CTkFrame(toggle_row, fg_color="transparent")
        info_frame.pack(side="left", expand=True, fill="x")

        ctk.CTkLabel(
            info_frame, text="Blue Light Filter",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color="#E6EDF3",
        ).pack(anchor="w")
        ctk.CTkLabel(
            info_frame,
            text="Reduces blue light emission by adjusting the monitor's gamma ramp.\n"
                 "Helps reduce eye strain during evening and night-time use.",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color="#8B949E",
            justify="left",
        ).pack(anchor="w", pady=(2, 0))

        # Toggle switch
        self._night_var = ctk.BooleanVar(value=nm.is_night_mode_on if nm else False)
        self._night_switch = ctk.CTkSwitch(
            toggle_row,
            text="",
            variable=self._night_var,
            onvalue=True, offvalue=False,
            progress_color="#FF8C42",
            button_color="#FFB347",
            width=56, height=28,
            command=self._toggle_night,
        )
        self._night_switch.pack(side="right", padx=(16, 0))

        # ── Intensity Slider ──────────────────────────────────────────────
        intensity_card = Card(self, title="Filter Intensity")
        intensity_card.pack(fill="x", padx=20, pady=(0, 12))

        ctk.CTkLabel(
            intensity_card,
            text="Adjust how strongly blue light is filtered. Higher = warmer, more orange screen.",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color="#8B949E",
        ).pack(anchor="w", padx=14, pady=(4, 0))

        intensity_val = nm.intensity if nm else 40
        self._intensity_slider = SliderRow(
            intensity_card, "Filter Strength", 0, 100, intensity_val,
            "%", "🔆", command=self._update_intensity,
        )
        self._intensity_slider.pack(fill="x", padx=14, pady=(0, 12))

        # Quick intensity buttons
        quick_frame = ctk.CTkFrame(intensity_card, fg_color="transparent")
        quick_frame.pack(fill="x", padx=14, pady=(0, 12))

        for label, val in [("Light (20%)", 20), ("Medium (40%)", 40), ("Strong (70%)", 70), ("Max (100%)", 100)]:
            ctk.CTkButton(
                quick_frame, text=label,
                fg_color="#21262D", hover_color="#2A1A08",
                border_color="#FF8C42", border_width=1,
                text_color="#FF8C42",
                font=ctk.CTkFont(family="Segoe UI", size=11),
                corner_radius=8, height=32,
                command=lambda v=val: self._set_intensity_quick(v),
            ).pack(side="left", padx=(0, 8))

        # ── Eye Care Mode ─────────────────────────────────────────────────
        eyecare_card = Card(self, title="Eye Care Mode")
        eyecare_card.pack(fill="x", padx=20, pady=(0, 12))

        ec_row = ctk.CTkFrame(eyecare_card, fg_color="transparent")
        ec_row.pack(fill="x", padx=14, pady=14)

        ctk.CTkLabel(ec_row, text="👁️", font=ctk.CTkFont(size=36)).pack(side="left", padx=(0, 16))

        ec_info = ctk.CTkFrame(ec_row, fg_color="transparent")
        ec_info.pack(side="left", expand=True, fill="x")
        ctk.CTkLabel(ec_info, text="Eye Care",
                     font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
                     text_color="#E6EDF3").pack(anchor="w")
        ctk.CTkLabel(ec_info,
                     text="Applies a mild warm filter (30%) optimised for extended screen time.\n"
                          "Recommended for daytime work sessions lasting 2+ hours.",
                     font=ctk.CTkFont(family="Segoe UI", size=12),
                     text_color="#8B949E", justify="left").pack(anchor="w", pady=(2, 0))

        self._eyecare_var = ctk.BooleanVar(value=False)
        ctk.CTkSwitch(
            ec_row, text="",
            variable=self._eyecare_var,
            onvalue=True, offvalue=False,
            progress_color="#3FB950",
            button_color="#5DDB70",
            width=56, height=28,
            command=self._toggle_eyecare,
        ).pack(side="right", padx=(16, 0))

        # ── Color Temperature Gamma ───────────────────────────────────────
        gamma_card = Card(self, title="Gamma Colour Temperature")
        gamma_card.pack(fill="x", padx=20, pady=(0, 20))

        ctk.CTkLabel(
            gamma_card,
            text="Apply software-level colour temperature correction via gamma ramp:",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color="#8B949E",
        ).pack(anchor="w", padx=14, pady=(4, 8))

        gamma_frame = ctk.CTkFrame(gamma_card, fg_color="transparent")
        gamma_frame.pack(fill="x", padx=14, pady=(0, 12))

        temp_hover = {"Warm": "#2A1A08", "Normal": "#0D2D35", "Cool": "#1A2540"}
        for label, preset, color in [
            ("🌅  Warm", "Warm", "#FF8C42"),
            ("⚪  Normal", "Normal", "#00D4FF"),
            ("❄️  Cool", "Cool", "#74B9FF"),
        ]:
            ctk.CTkButton(
                gamma_frame, text=label,
                fg_color="#21262D", hover_color=temp_hover[preset],
                border_color=color, border_width=1,
                text_color=color,
                font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
                corner_radius=10, height=40,
                command=lambda p=preset: self._apply_gamma(p),
            ).pack(side="left", padx=(0, 8), expand=True, fill="x")

        ctk.CTkButton(
            gamma_frame, text="↺  Reset Gamma",
            fg_color="#21262D", hover_color="#252C35",
            border_color="#8B949E", border_width=1,
            text_color="#8B949E",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            corner_radius=10, height=40,
            command=self._reset_gamma,
        ).pack(side="left", padx=(0, 0), expand=True, fill="x")

    def _toggle_night(self):
        nm = self._state.get("night_mode")
        if not nm:
            return
        if self._night_var.get():
            nm.enable_night_mode(self._intensity_slider.get())
        else:
            nm.disable_night_mode()

    def _update_intensity(self, value: float):
        nm = self._state.get("night_mode")
        if nm and nm.is_night_mode_on:
            nm.enable_night_mode(int(value))

    def _set_intensity_quick(self, value: int):
        self._intensity_slider.set(value)
        nm = self._state.get("night_mode")
        if nm:
            nm.enable_night_mode(value)
            self._night_var.set(True)

    def _toggle_eyecare(self):
        nm = self._state.get("night_mode")
        if not nm:
            return
        if self._eyecare_var.get():
            nm.enable_eye_care()
            self._night_var.set(True)
            self._intensity_slider.set(30)
        else:
            nm.disable_night_mode()
            self._night_var.set(False)

    def _apply_gamma(self, preset: str):
        nm = self._state.get("night_mode")
        if nm:
            nm.apply_color_temperature_gamma(preset)

    def _reset_gamma(self):
        nm = self._state.get("night_mode")
        if nm:
            nm.disable_night_mode()
            self._night_var.set(False)
            self._eyecare_var.set(False)
