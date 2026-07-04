"""
ui/pages/schedule.py — Auto brightness scheduler page.
"""

import customtkinter as ctk
from ui.widgets.card import Card
from scheduler import ScheduleEntry


class SchedulePage(ctk.CTkScrollableFrame):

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
            self, text="Auto Brightness Schedule",
            font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"),
            text_color="#E6EDF3",
        ).pack(anchor="w", padx=20, pady=(20, 0))
        ctk.CTkLabel(
            self, text="Automatically adjust brightness at specific times of day",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color="#8B949E",
        ).pack(anchor="w", padx=20, pady=(2, 16))

        # ── Master Enable ─────────────────────────────────────────────────
        sched = self._state.get("scheduler")
        enable_card = Card(self, title="Scheduler")
        enable_card.pack(fill="x", padx=20, pady=(0, 12))

        en_row = ctk.CTkFrame(enable_card, fg_color="transparent")
        en_row.pack(fill="x", padx=14, pady=14)

        ctk.CTkLabel(en_row, text="⏰", font=ctk.CTkFont(size=36)).pack(side="left", padx=(0, 16))

        info_f = ctk.CTkFrame(en_row, fg_color="transparent")
        info_f.pack(side="left", expand=True, fill="x")
        ctk.CTkLabel(info_f, text="Auto Brightness",
                     font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
                     text_color="#E6EDF3").pack(anchor="w")
        ctk.CTkLabel(info_f,
                     text="The scheduler checks every 30 seconds and applies the most recent rule.",
                     font=ctk.CTkFont(family="Segoe UI", size=12),
                     text_color="#8B949E").pack(anchor="w", pady=(2, 0))

        self._sched_var = ctk.BooleanVar(value=sched.is_running if sched else False)
        ctk.CTkSwitch(
            en_row, text="",
            variable=self._sched_var,
            onvalue=True, offvalue=False,
            progress_color=self.ACCENT,
            width=56, height=28,
            command=self._toggle_scheduler,
        ).pack(side="right", padx=(16, 0))

        # ── Add New Entry ─────────────────────────────────────────────────
        add_card = Card(self, title="Add Schedule Entry")
        add_card.pack(fill="x", padx=20, pady=(0, 12))

        add_row = ctk.CTkFrame(add_card, fg_color="transparent")
        add_row.pack(fill="x", padx=14, pady=12)

        ctk.CTkLabel(add_row, text="Time:", font=ctk.CTkFont(family="Segoe UI", size=13),
                     text_color="#C9D1D9").pack(side="left", padx=(0, 8))

        self._hour_var = ctk.StringVar(value="08")
        self._min_var  = ctk.StringVar(value="00")

        hour_spin = ctk.CTkEntry(add_row, textvariable=self._hour_var,
                                  width=48, font=ctk.CTkFont(family="Consolas", size=14),
                                  fg_color="#21262D", border_color="#30363D", text_color="#C9D1D9")
        hour_spin.pack(side="left")
        ctk.CTkLabel(add_row, text=":", font=ctk.CTkFont(family="Consolas", size=18, weight="bold"),
                     text_color=self.ACCENT).pack(side="left", padx=4)
        min_spin = ctk.CTkEntry(add_row, textvariable=self._min_var,
                                 width=48, font=ctk.CTkFont(family="Consolas", size=14),
                                 fg_color="#21262D", border_color="#30363D", text_color="#C9D1D9")
        min_spin.pack(side="left", padx=(0, 16))

        ctk.CTkLabel(add_row, text="Brightness:", font=ctk.CTkFont(family="Segoe UI", size=13),
                     text_color="#C9D1D9").pack(side="left", padx=(0, 8))

        self._br_entry_var = ctk.StringVar(value="70")
        br_entry = ctk.CTkEntry(add_row, textvariable=self._br_entry_var,
                                 width=56, font=ctk.CTkFont(family="Consolas", size=14),
                                 fg_color="#21262D", border_color="#30363D", text_color="#C9D1D9")
        br_entry.pack(side="left")
        ctk.CTkLabel(add_row, text="%", font=ctk.CTkFont(family="Segoe UI", size=13),
                     text_color="#8B949E").pack(side="left", padx=(4, 16))

        ctk.CTkLabel(add_row, text="Label:", font=ctk.CTkFont(family="Segoe UI", size=13),
                     text_color="#C9D1D9").pack(side="left", padx=(0, 8))

        self._label_var = ctk.StringVar(value="Morning")
        label_entry = ctk.CTkEntry(add_row, textvariable=self._label_var,
                                    width=100, font=ctk.CTkFont(family="Segoe UI", size=13),
                                    fg_color="#21262D", border_color="#30363D", text_color="#C9D1D9")
        label_entry.pack(side="left", padx=(0, 16))

        ctk.CTkButton(
            add_row, text="➕  Add",
            fg_color=self.ACCENT, hover_color="#33DDFF",
            text_color="#0D1117",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            corner_radius=10, height=38, width=90,
            command=self._add_entry,
        ).pack(side="left")

        # Quick presets
        preset_row = ctk.CTkFrame(add_card, fg_color="transparent")
        preset_row.pack(fill="x", padx=14, pady=(0, 12))

        ctk.CTkLabel(preset_row, text="Quick add:", font=ctk.CTkFont(family="Segoe UI", size=12),
                     text_color="#8B949E").pack(side="left", padx=(0, 8))

        default_entries = [
            ("🌅 Morning (7:00, 70%)",  7,  0, 70, "Morning"),
            ("☀️ Noon (12:00, 90%)",   12,  0, 90, "Noon"),
            ("🌆 Evening (18:00, 60%)", 18,  0, 60, "Evening"),
            ("🌙 Night (22:00, 30%)",   22,  0, 30, "Night"),
        ]
        for text, h, m, br, lbl in default_entries:
            ctk.CTkButton(
                preset_row, text=text,
                fg_color="#21262D", hover_color="#0D2D35",
                border_color="#30363D", border_width=1,
                text_color="#8B949E",
                font=ctk.CTkFont(family="Segoe UI", size=11),
                corner_radius=8, height=30,
                command=lambda hh=h, mm=m, bb=br, ll=lbl: self._add_preset(hh, mm, bb, ll),
            ).pack(side="left", padx=(0, 6))

        # ── Entries List ──────────────────────────────────────────────────
        self._list_card = Card(self, title="Scheduled Rules")
        self._list_card.pack(fill="x", padx=20, pady=(0, 20))
        self._refresh_list()

    def _toggle_scheduler(self):
        sched = self._state.get("scheduler")
        if not sched:
            return
        if self._sched_var.get():
            sched.start()
        else:
            sched.stop()

    def _add_entry(self):
        try:
            h  = int(self._hour_var.get()) % 24
            m  = int(self._min_var.get()) % 60
            br = max(0, min(100, int(self._br_entry_var.get())))
            lbl = self._label_var.get().strip() or f"{h:02d}:{m:02d}"
            sched = self._state.get("scheduler")
            if sched:
                sched.add_entry(h, m, br, lbl)
                self._save_schedule()
                self._refresh_list()
        except ValueError:
            pass

    def _add_preset(self, h, m, br, lbl):
        sched = self._state.get("scheduler")
        if sched:
            sched.add_entry(h, m, br, lbl)
            self._save_schedule()
            self._refresh_list()

    def _remove_entry(self, idx: int):
        sched = self._state.get("scheduler")
        if sched:
            sched.remove_entry(idx)
            self._save_schedule()
            self._refresh_list()

    def _save_schedule(self):
        sched    = self._state.get("scheduler")
        settings = self._state.get("settings", {})
        import config
        if sched:
            settings["schedule_entries"] = sched.serialize_entries()
            config.save_settings(settings)

    def _refresh_list(self):
        # Destroy previous entry rows
        for widget in self._list_card.winfo_children():
            if hasattr(widget, "_is_entry_row"):
                widget.destroy()

        sched = self._state.get("scheduler")
        entries = sched.get_entries() if sched else []

        if not entries:
            lbl = ctk.CTkLabel(
                self._list_card,
                text="No scheduled rules yet. Add one above.",
                font=ctk.CTkFont(family="Segoe UI", size=13),
                text_color="#4A5568",
            )
            lbl._is_entry_row = True
            lbl.pack(padx=14, pady=16)
            return

        for i, entry in enumerate(entries):
            row = ctk.CTkFrame(self._list_card, fg_color="#21262D", corner_radius=8)
            row._is_entry_row = True
            row.pack(fill="x", padx=14, pady=(4, 0))

            ctk.CTkLabel(row, text=f"{entry.hour:02d}:{entry.minute:02d}",
                         font=ctk.CTkFont(family="Consolas", size=16, weight="bold"),
                         text_color=self.ACCENT, width=64).pack(side="left", padx=(12, 8), pady=10)
            ctk.CTkLabel(row, text=entry.label,
                         font=ctk.CTkFont(family="Segoe UI", size=13),
                         text_color="#C9D1D9").pack(side="left")
            ctk.CTkLabel(row, text=f"☀️  {entry.brightness}%",
                         font=ctk.CTkFont(family="Segoe UI", size=13),
                         text_color="#FFD700").pack(side="left", padx=16)
            ctk.CTkButton(
                row, text="✕", width=32, height=28,
                fg_color="transparent", hover_color="#3D1515",
                text_color="#F85149",
                font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                command=lambda idx=i: self._remove_entry(idx),
            ).pack(side="right", padx=8, pady=6)

        # Bottom padding
        pad = ctk.CTkFrame(self._list_card, fg_color="transparent", height=8)
        pad._is_entry_row = True
        pad.pack()
