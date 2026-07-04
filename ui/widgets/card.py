"""
ui/widgets/card.py — Reusable glassmorphic card container widget.
"""

import customtkinter as ctk


class Card(ctk.CTkFrame):
    """
    A dark card container with a subtle border and optional title label.
    Used as the base container for all control groups on each page.
    """

    CARD_BG     = "#161B22"
    CARD_BORDER = "#30363D"
    TITLE_COLOR = "#8B949E"

    def __init__(self, master, title: str = "", **kwargs):
        kwargs.setdefault("fg_color",     self.CARD_BG)
        kwargs.setdefault("border_color", self.CARD_BORDER)
        kwargs.setdefault("border_width", 1)
        kwargs.setdefault("corner_radius", 12)
        super().__init__(master, **kwargs)

        if title:
            self._title_label = ctk.CTkLabel(
                self,
                text=title.upper(),
                font=ctk.CTkFont(family="Segoe UI", size=10, weight="bold"),
                text_color=self.TITLE_COLOR,
            )
            self._title_label.pack(anchor="w", padx=14, pady=(12, 2))

    def get_content_frame(self) -> "Card":
        """Return self — content is placed directly in the card."""
        return self
