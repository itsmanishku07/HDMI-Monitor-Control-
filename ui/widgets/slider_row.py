"""
ui/widgets/slider_row.py — Labelled slider widget with live value readout.
"""

import customtkinter as ctk
from typing import Callable, Optional


class SliderRow(ctk.CTkFrame):
    """
    A horizontal row containing:
      [Icon] [Label]          [Value Badge]
      [━━━━━━━━━━━━━━━━━━━━━]
    Used for brightness, contrast, sharpness, etc.
    """

    ACCENT   = "#00D4FF"
    BG       = "transparent"
    LABEL_FG = "#C9D1D9"
    VALUE_FG = "#00D4FF"
    UNIT_FG  = "#8B949E"

    def __init__(
        self,
        master,
        label: str,
        from_: float = 0,
        to: float = 100,
        initial: float = 50,
        unit: str = "%",
        icon: str = "",
        command: Optional[Callable[[float], None]] = None,
        disabled: bool = False,
        **kwargs,
    ):
        kwargs.setdefault("fg_color", self.BG)
        super().__init__(master, **kwargs)

        self._command = command
        self._unit    = unit
        self._disabled = disabled

        # ── Header row ──────────────────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=2, pady=(4, 0))

        self._icon_label = ctk.CTkLabel(
            header,
            text=icon,
            font=ctk.CTkFont(size=16),
            text_color=self.ACCENT,
            width=24,
        )
        self._icon_label.pack(side="left", padx=(0, 6))

        self._label = ctk.CTkLabel(
            header,
            text=label,
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=self.LABEL_FG,
        )
        self._label.pack(side="left")

        # Value badge (right side)
        self._value_frame = ctk.CTkFrame(
            header,
            fg_color="#0D1117",
            corner_radius=8,
        )
        self._value_frame.pack(side="right", padx=4)

        self._value_label = ctk.CTkLabel(
            self._value_frame,
            text=f"{int(initial)}",
            font=ctk.CTkFont(family="Consolas", size=14, weight="bold"),
            text_color=self.VALUE_FG,
            width=30,
        )
        self._value_label.pack(side="left", padx=(8, 2), pady=2)

        ctk.CTkLabel(
            self._value_frame,
            text=unit,
            font=ctk.CTkFont(family="Segoe UI", size=11),
            text_color=self.UNIT_FG,
        ).pack(side="left", padx=(0, 8), pady=2)

        # ── Slider ───────────────────────────────────────────────────────
        self._slider = ctk.CTkSlider(
            self,
            from_=from_,
            to=to,
            number_of_steps=int(to - from_),
            command=self._on_change,
            progress_color=self.ACCENT,
            button_color=self.ACCENT,
            button_hover_color="#33DDFF",
            fg_color="#21262D",
            height=14,
        )
        self._slider.set(initial)
        self._slider.pack(fill="x", padx=2, pady=(4, 8))

        if disabled:
            self._slider.configure(state="disabled")
            self._label.configure(text_color="#4A5568")
            self._icon_label.configure(text_color="#4A5568")
            self._value_label.configure(text_color="#4A5568")

    def _on_change(self, value: float):
        self._value_label.configure(text=f"{int(value)}")
        if self._command:
            self._command(value)

    def get(self) -> float:
        return self._slider.get()

    def set(self, value: float):
        self._slider.set(value)
        self._value_label.configure(text=f"{int(value)}")

    def set_command(self, fn: Callable[[float], None]):
        self._command = fn

    def enable(self):
        self._slider.configure(state="normal")
        self._label.configure(text_color=self.LABEL_FG)
        self._icon_label.configure(text_color=self.ACCENT)
        self._value_label.configure(text_color=self.VALUE_FG)

    def disable(self):
        self._slider.configure(state="disabled")
        self._label.configure(text_color="#4A5568")
        self._icon_label.configure(text_color="#4A5568")
        self._value_label.configure(text_color="#4A5568")
