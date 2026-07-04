import customtkinter as ctk
from ui.widgets.card import Card
from ui.widgets.slider_row import SliderRow
class AnimationsPage(ctk.CTkScrollableFrame):
    ACCENT = "#00D4FF"
    BG     = "#0D1117"
    ANIMATIONS = [
        "Matrix Digital Rain",
        "3D Shape Swarm",
        "3D Rotating Sphere",
        "3D Rotating Cube",
        "3D Rotating Pyramid",
        "3D Rotating Torus"
    ]
    def __init__(self, master, app_state, **kwargs):
        kwargs.setdefault("fg_color", self.BG)
        kwargs.setdefault("scrollbar_button_color", "#30363D")
        super().__init__(master, **kwargs)
        self._state = app_state
        self._selected_anim = self.ANIMATIONS[0]
        self._anim_btns = []
        self._build()
    def _build(self):
        ctk.CTkLabel(
            self, text="Animations",
            font=ctk.CTkFont(family="Segoe UI", size=26, weight="bold"),
            text_color="#FFFFFF",
        ).pack(anchor="w", padx=24, pady=(24, 0))
        ctk.CTkLabel(
            self, text="Display full-screen custom animations on the secondary monitor",
            font=ctk.CTkFont(family="Segoe UI", size=14),
            text_color="#8B949E",
        ).pack(anchor="w", padx=24, pady=(4, 24))
        main_card = Card(self, title="Display Engine")
        main_card.pack(fill="x", padx=24, pady=(0, 16))
        content = ctk.CTkFrame(main_card, fg_color="transparent")
        content.pack(fill="x", padx=16, pady=16)
        ctk.CTkLabel(
            content, text="Select Animation:",
            font=ctk.CTkFont(family="Segoe UI", size=14),
            text_color="#C9D1D9",
        ).pack(anchor="w", pady=(0, 12))
        grid_frame = ctk.CTkFrame(content, fg_color="transparent")
        grid_frame.pack(fill="x", pady=(0, 20))
        grid_frame.columnconfigure((0, 1), weight=1)
        icons = ["🟩", "☄️", "🌐", "🧊", "🔺", "🍩"]
        for i, anim in enumerate(self.ANIMATIONS):
            btn = ctk.CTkButton(
                grid_frame,
                text=f"{icons[i]}  {anim}",
                font=ctk.CTkFont(family="Segoe UI", size=14),
                fg_color="#1C2128",
                hover_color="#30363D",
                border_color="#30363D",
                border_width=1,
                corner_radius=8,
                height=48,
                command=lambda a=anim: self._select_anim(a)
            )
            row = i // 2
            col = i % 2
            padx = (0, 8) if col == 0 else (8, 0)
            pady = (0, 12) if row < 2 else 0
            btn.grid(row=row, column=col, sticky="ew", padx=padx, pady=pady)
            self._anim_btns.append({"name": anim, "widget": btn})
        self._select_anim(self.ANIMATIONS[0])
        self._speed_slider = SliderRow(
            content, "Animation Speed", 1, 15, 3, "", "💨",
        )
        self._speed_slider.pack(fill="x", pady=(16, 16))
        btn_row = ctk.CTkFrame(content, fg_color="transparent")
        btn_row.pack(fill="x", pady=(8, 0))
        ctk.CTkButton(
            btn_row, text="▶ Play on Display",
            fg_color="#3FB950", hover_color="#2EA043",
            text_color="#FFFFFF",
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            corner_radius=8, height=44,
            command=self._play_animation,
        ).pack(side="left", padx=(0, 12))
        ctk.CTkButton(
            btn_row, text="⏹ Stop",
            fg_color="#1C2128", hover_color="#3D1515",
            border_color="#F85149", border_width=1,
            text_color="#F85149",
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            corner_radius=8, height=44,
            command=self._stop_animation,
        ).pack(side="left")
    def _select_anim(self, name: str):
        self._selected_anim = name
        for btn_info in self._anim_btns:
            btn = btn_info["widget"]
            if btn_info["name"] == name:
                btn.configure(fg_color="#161B22", border_color=self.ACCENT, text_color=self.ACCENT)
            else:
                btn.configure(fg_color="#1C2128", border_color="#30363D", text_color="#FFFFFF")
    def _play_animation(self):
        sc = self._state.get("screensaver")
        if sc:
            anim_type = self._selected_anim
            speed = int(self._speed_slider.get())
            sc.start_animation(anim_type, speed)
    def _stop_animation(self):
        sc = self._state.get("screensaver")
        if sc:
            sc.stop_animation()
    def refresh(self):
        pass