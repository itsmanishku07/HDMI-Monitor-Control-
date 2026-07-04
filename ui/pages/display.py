"""
ui/pages/display.py — Display settings page.
Resolution, refresh rate, orientation, and monitor arrangement.
"""
import customtkinter as ctk
from ui.widgets.card import Card
import display_settings as ds


ORIENTATIONS = ["Landscape", "Portrait", "Landscape (flipped)", "Portrait (flipped)"]
ARRANGEMENTS = ["Extend Right", "Extend Left", "Extend Above", "Extend Below"]


class DisplayPage(ctk.CTkScrollableFrame):

    ACCENT = "#00D4FF"
    BG     = "#0D1117"

    def __init__(self, master, app_state, **kwargs):
        kwargs.setdefault("fg_color", self.BG)
        kwargs.setdefault("scrollbar_button_color", "#30363D")
        super().__init__(master, **kwargs)
        self._state = app_state
        self._monitor_idx = app_state.get("settings", {}).get("target_monitor_index", 1)
        self._res_list: list = []
        self._build()

    def _build(self):
        ctk.CTkLabel(
            self, text="Display Settings",
            font=ctk.CTkFont(family="Segoe UI", size=26, weight="bold"),
            text_color="#FFFFFF",
        ).pack(anchor="w", padx=24, pady=(24, 0))
        ctk.CTkLabel(
            self, text="Resolution, refresh rate, orientation and arrangement",
            font=ctk.CTkFont(family="Segoe UI", size=14),
            text_color="#8B949E",
        ).pack(anchor="w", padx=24, pady=(4, 24))

        # ── Resolution & Refresh ─────────────────────────────────────────
        res_card = Card(self, title="Resolution & Refresh Rate")
        res_card.pack(fill="x", padx=24, pady=(0, 16))

        row1 = ctk.CTkFrame(res_card, fg_color="transparent")
        row1.pack(fill="x", padx=16, pady=(16, 12))

        ctk.CTkLabel(row1, text="Resolution:", font=ctk.CTkFont(family="Segoe UI", size=13),
                     text_color="#C9D1D9", width=110, anchor="w").pack(side="left")

        # Populate resolutions in background to avoid blocking
        self._res_menu = ctk.CTkOptionMenu(
            row1, values=["Loading…"],
            fg_color="#1C2128", button_color="#21262D",
            button_hover_color="#30363D", dropdown_fg_color="#161B22",
            text_color="#E6EDF3", font=ctk.CTkFont(family="Segoe UI", size=14),
            width=200, height=36, corner_radius=8,
            command=self._on_res_selected,
        )
        self._res_menu.pack(side="left", padx=(0, 24))

        ctk.CTkLabel(row1, text="Refresh Rate:", font=ctk.CTkFont(family="Segoe UI", size=13),
                     text_color="#C9D1D9", width=110, anchor="w").pack(side="left")

        self._refresh_menu = ctk.CTkOptionMenu(
            row1, values=["—"],
            fg_color="#1C2128", button_color="#21262D",
            button_hover_color="#30363D", dropdown_fg_color="#161B22",
            text_color="#E6EDF3", font=ctk.CTkFont(family="Segoe UI", size=14),
            width=120, height=36, corner_radius=8,
        )
        self._refresh_menu.pack(side="left")

        apply_row = ctk.CTkFrame(res_card, fg_color="transparent")
        apply_row.pack(fill="x", padx=16, pady=(0, 16))

        ctk.CTkButton(
            apply_row, text="Apply Resolution",
            fg_color=self.ACCENT, hover_color="#33DDFF",
            text_color="#0D1117",
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            corner_radius=12, height=44, width=180,
            command=self._apply_resolution,
        ).pack(side="left")

        self._res_status = ctk.CTkLabel(
            apply_row, text="", font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color="#3FB950",
        )
        self._res_status.pack(side="left", padx=12)

        # ── Orientation ──────────────────────────────────────────────────
        orient_card = Card(self, title="Orientation")
        orient_card.pack(fill="x", padx=24, pady=(0, 16))

        orient_frame = ctk.CTkFrame(orient_card, fg_color="transparent")
        orient_frame.pack(fill="x", padx=16, pady=16)

        orient_icons = {"Landscape": "🖥️", "Portrait": "📱", "Landscape (flipped)": "🔄", "Portrait (flipped)": "🔃"}
        for name in ORIENTATIONS:
            btn = ctk.CTkButton(
                orient_frame, text=f"{orient_icons[name]}  {name}",
                fg_color="#1C2128", hover_color="#0D2D35",
                border_color=self.ACCENT, border_width=1,
                text_color="#E6EDF3",
                font=ctk.CTkFont(family="Segoe UI", size=13),
                corner_radius=12, height=44,
                command=lambda n=name: self._set_orientation(n),
            )
            btn.pack(side="left", padx=(0, 10), expand=True, fill="x")

        # ── Monitor Arrangement ──────────────────────────────────────────
        arr_card = Card(self, title="Monitor Arrangement")
        arr_card.pack(fill="x", padx=24, pady=(0, 16))

        ctk.CTkLabel(
            arr_card,
            text="Position the secondary monitor relative to your laptop screen:",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color="#8B949E",
        ).pack(anchor="w", padx=16, pady=(8, 12))

        arr_frame = ctk.CTkFrame(arr_card, fg_color="transparent")
        arr_frame.pack(fill="x", padx=16, pady=(0, 12))

        arr_icons = {
            "Extend Right": "➡️",
            "Extend Left":  "⬅️",
            "Extend Above": "⬆️",
            "Extend Below": "⬇️",
        }
        for name in ARRANGEMENTS:
            btn = ctk.CTkButton(
                arr_frame, text=f"{arr_icons[name]}  {name}",
                fg_color="#1C2128", hover_color="#2D1545",
                border_color="#A855F7", border_width=1,
                text_color="#A855F7",
                font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                corner_radius=12, height=44,
                command=lambda n=name: self._set_arrangement(n),
            )
            btn.pack(side="left", padx=(0, 10), expand=True, fill="x")

        arr_warn = ctk.CTkLabel(
            arr_card,
            text="⚠️  Changing arrangement may briefly flicker the screen — this is normal.",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color="#8B949E",
        )
        arr_warn.pack(anchor="w", padx=16, pady=(0, 16))

        # ── Primary Monitor Toggle ───────────────────────────────────────
        primary_card = Card(self, title="Primary Display")
        primary_card.pack(fill="x", padx=24, pady=(0, 32))

        prim_frame = ctk.CTkFrame(primary_card, fg_color="transparent")
        prim_frame.pack(fill="x", padx=16, pady=16)

        ctk.CTkLabel(
            prim_frame,
            text="The primary display is where new windows open by default.",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color="#8B949E",
        ).pack(side="left", padx=(0, 24))

        ctk.CTkButton(
            prim_frame,
            text="Set Secondary as Primary",
            fg_color="#1C2128", hover_color="#3D2015",
            border_color="#FF6B35", border_width=1,
            text_color="#FF6B35",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            corner_radius=12, height=44,
            command=self._set_as_primary,
        ).pack(side="right")

        # Load resolutions on main thread 100ms after widget is shown
        self.after(100, self._load_resolutions)

    def _load_resolutions(self):
        try:
            resolutions = ds.get_supported_resolutions(self._monitor_idx)
            self._res_list = resolutions
            labels = [f"{w} x {h}" for w, h in resolutions]  # plain 'x' — no Unicode

            # Get current resolution for pre-selection
            info = ds.get_monitor_info(self._monitor_idx)
            current_label = None
            if info and info.get("width") and info.get("height"):
                current_label = f"{info['width']} x {info['height']}"

            self._populate_res_menu(labels, current_label)
        except Exception as e:
            print(f"[DisplayPage] Error loading resolutions: {e}")
            self._res_menu.configure(values=[f"Error: {e}"])

    def _populate_res_menu(self, labels, current_label):
        if labels:
            self._res_menu.configure(values=labels)
            if current_label and current_label in labels:
                self._res_menu.set(current_label)
            elif labels:
                self._res_menu.set(labels[0])
            self._on_res_selected(self._res_menu.get())
        else:
            self._res_menu.configure(values=["No resolutions found"])

    def _on_res_selected(self, label: str):
        """Populate the refresh rate dropdown when a resolution is chosen."""
        try:
            # Labels use plain 'x' separator: '1920 x 1080'
            parts = label.split(" x ")
            if len(parts) != 2:
                return
            w, h = int(parts[0].strip()), int(parts[1].strip())
            rates = ds.get_supported_refresh_rates(self._monitor_idx, w, h)
            rate_labels = [f"{r} Hz" for r in rates]
            self._refresh_menu.configure(values=rate_labels or ["—"])
            if rate_labels:
                self._refresh_menu.set(rate_labels[0])
        except Exception as e:
            print(f"[DisplayPage] Error loading refresh rates: {e}")

    def _apply_resolution(self):
        try:
            res_label = self._res_menu.get()
            ref_label = self._refresh_menu.get()
            parts = res_label.split(" x ")
            if len(parts) != 2:
                return
            w, h = int(parts[0].strip()), int(parts[1].strip())
            ref  = int(ref_label.replace(" Hz", "").strip()) if "Hz" in ref_label else 0
            ok   = ds.set_resolution(self._monitor_idx, w, h, ref)
            msg  = "✅ Applied!" if ok else "❌ Failed — unsupported mode"
            color = "#3FB950" if ok else "#F85149"
            self._res_status.configure(text=msg, text_color=color)
            self.after(3000, lambda: self._res_status.configure(text=""))
        except Exception as e:
            self._res_status.configure(text=f"❌ {e}", text_color="#F85149")

    def _set_orientation(self, name: str):
        ds.set_orientation(self._monitor_idx, name)

    def _set_arrangement(self, name: str):
        primary_idx = 0 if self._monitor_idx == 1 else 1
        ds.apply_quick_position(primary_idx, self._monitor_idx, name)

    def _set_as_primary(self):
        ds.set_monitor_position(self._monitor_idx, 0, 0)
