"""
ui/sidebar.py — Left navigation sidebar with icon + label buttons.
"""

import customtkinter as ctk
from typing import Callable, List, Tuple


NAV_ITEMS: List[Tuple[str, str, str]] = [
    ("dashboard",  "🏠", "Dashboard"),
    ("hardware",   "🎛️", "Hardware"),
    ("display",    "🖥️", "Display"),
    ("nightmode",  "🌙", "Night Mode"),
    ("schedule",   "⏰", "Schedule"),
    ("info",       "ℹ️", "Info"),
]


class Sidebar(ctk.CTkFrame):

    SIDEBAR_BG     = "#0D1117"
    ITEM_BG        = "transparent"
    ITEM_HOVER     = "#161B22"
    ITEM_SELECTED  = "#1C2128"
    ITEM_BORDER    = "#00D4FF"
    ACCENT         = "#00D4FF"
    TEXT_FG        = "#8B949E"
    TEXT_SELECTED  = "#FFFFFF"

    def __init__(self, master, on_navigate: Callable[[str], None], **kwargs):
        kwargs.setdefault("fg_color",   self.SIDEBAR_BG)
        kwargs.setdefault("width",      200)
        kwargs.setdefault("corner_radius", 0)
        super().__init__(master, **kwargs)
        self.pack_propagate(False)

        self._on_navigate  = on_navigate
        self._active_page  = "dashboard"
        self._nav_buttons  = {}

        self._build()

    def _build(self):
        # ── App Logo / Brand ─────────────────────────────────────────────
        logo_frame = ctk.CTkFrame(self, fg_color="transparent")
        logo_frame.pack(fill="x", padx=16, pady=(20, 8))

        ctk.CTkLabel(
            logo_frame,
            text="🖥️",
            font=ctk.CTkFont(size=32),
        ).pack(anchor="w")

        ctk.CTkLabel(
            logo_frame,
            text="Monitor",
            font=ctk.CTkFont(family="Segoe UI", size=17, weight="bold"),
            text_color="#E6EDF3",
        ).pack(anchor="w")

        ctk.CTkLabel(
            logo_frame,
            text="Control Pro",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=self.ACCENT,
        ).pack(anchor="w")

        # Divider
        ctk.CTkFrame(self, fg_color="#21262D", height=1).pack(fill="x", padx=16, pady=(12, 8))

        ctk.CTkLabel(
            self,
            text="NAVIGATION",
            font=ctk.CTkFont(family="Segoe UI", size=9, weight="bold"),
            text_color="#4A5568",
        ).pack(anchor="w", padx=20, pady=(4, 4))

        # ── Navigation Buttons ───────────────────────────────────────────
        for page_id, icon, label in NAV_ITEMS:
            btn = self._make_nav_btn(page_id, icon, label)
            self._nav_buttons[page_id] = btn

        # Divider + bottom area
        ctk.CTkFrame(self, fg_color="#21262D", height=1).pack(fill="x", padx=16, pady=(8, 8))

        

       

        

        # Activate default
        self.set_active("dashboard")

    def _make_nav_btn(self, page_id: str, icon: str, label: str) -> ctk.CTkFrame:
        """Create a navigation button as a clickable frame with icon + label."""
        container = ctk.CTkFrame(
            self,
            fg_color=self.ITEM_BG,
            corner_radius=8,
            cursor="hand2",
            height=38,
        )
        container.pack_propagate(False)
        container.pack(fill="x", padx=12, pady=4)

        # Left accent bar (only visible when selected)
        accent_bar = ctk.CTkFrame(container, fg_color="transparent", width=3, corner_radius=2)
        accent_bar.pack(side="left", fill="y", padx=(6, 0), pady=6)
        container._accent_bar = accent_bar

        icon_lbl = ctk.CTkLabel(
            container,
            text=icon,
            font=ctk.CTkFont(size=18),
            width=28,
        )
        icon_lbl.pack(side="left", padx=(6, 8), pady=10)
        container._icon_lbl = icon_lbl

        text_lbl = ctk.CTkLabel(
            container,
            text=label,
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color=self.TEXT_FG,
            anchor="w",
        )
        text_lbl.pack(side="left", fill="x", expand=True)
        container._text_lbl = text_lbl

        # Bind click + hover events to all children
        for widget in (container, icon_lbl, text_lbl, accent_bar):
            widget.bind("<Button-1>", lambda e, pid=page_id: self._on_click(pid))
            widget.bind("<Enter>",    lambda e, c=container, pid=page_id: self._on_hover(c, pid))
            widget.bind("<Leave>",    lambda e, c=container, pid=page_id: self._on_leave(c, pid))

        return container

    def _on_click(self, page_id: str):
        self.set_active(page_id)
        self._on_navigate(page_id)

    def _on_hover(self, container, page_id: str):
        if page_id != self._active_page:
            container.configure(fg_color=self.ITEM_HOVER)

    def _on_leave(self, container, page_id: str):
        if page_id != self._active_page:
            container.configure(fg_color=self.ITEM_BG)

    def set_active(self, page_id: str):
        # Deselect old
        if self._active_page in self._nav_buttons:
            old = self._nav_buttons[self._active_page]
            old.configure(fg_color=self.ITEM_BG)
            old._accent_bar.configure(fg_color="transparent")
            old._text_lbl.configure(
                text_color=self.TEXT_FG,
                font=ctk.CTkFont(family="Segoe UI", size=13),
            )

        # Select new
        self._active_page = page_id
        if page_id in self._nav_buttons:
            new = self._nav_buttons[page_id]
            new.configure(fg_color=self.ITEM_SELECTED)
            new._accent_bar.configure(fg_color=self.ITEM_BORDER)
            new._text_lbl.configure(
                text_color=self.TEXT_SELECTED,
                font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            )
