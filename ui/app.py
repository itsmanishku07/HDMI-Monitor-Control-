"""
ui/app.py — Main CustomTkinter application window.
Assembles sidebar + content area and manages page navigation.
"""

import customtkinter as ctk
from ui.sidebar import Sidebar
from ui.pages.dashboard import DashboardPage
from ui.pages.hardware  import HardwarePage
from ui.pages.display   import DisplayPage
from ui.pages.nightmode import NightModePage
from ui.pages.schedule  import SchedulePage
from ui.pages.info      import InfoPage


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

BG_MAIN   = "#0D1117"
BG_HEADER = "#161B22"
ACCENT    = "#00D4FF"


class App(ctk.CTk):

    def __init__(self, app_state: dict):
        super().__init__()
        self._state = app_state
        self._pages: dict[str, ctk.CTkFrame] = {}
        self._current_page: str | None = None

        self._setup_window()
        self._build_layout()
        self._navigate("dashboard")

    # ── Window Setup ─────────────────────────────────────────────────────

    def _setup_window(self):
        self.title("Monitor Control Pro")
        self.geometry("960x640")
        self.minsize(800, 560)
        self.configure(fg_color=BG_MAIN)

        # Center on screen
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x  = (sw - 960) // 2
        y  = (sh - 640) // 2
        self.geometry(f"960x640+{x}+{y}")

        # Minimize to tray behaviour
        if self._state.get("settings", {}).get("minimize_to_tray", True):
            self.protocol("WM_DELETE_WINDOW", self._on_close)

    # ── Layout ────────────────────────────────────────────────────────────

    def _build_layout(self):
        # Root grid: sidebar | content
        self.columnconfigure(0, weight=0)  # sidebar (fixed)
        self.columnconfigure(1, weight=1)  # content (fills)
        self.rowconfigure(0, weight=0)     # header
        self.rowconfigure(1, weight=1)     # body

        # ── Top Header Bar ───────────────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color=BG_HEADER, height=50, corner_radius=0)
        header.grid(row=0, column=0, columnspan=2, sticky="ew")
        header.grid_propagate(False)

        ctk.CTkLabel(
            header,
            text="🖥️  Monitor Control Pro",
            font=ctk.CTkFont(family="Segoe UI", size=15, weight="bold"),
            text_color="#E6EDF3",
        ).pack(side="left", padx=20, pady=12)

        # Separator line under header
        ctk.CTkFrame(self, fg_color="#21262D", height=1).grid(
            row=0, column=0, columnspan=2, sticky="sew", padx=0, pady=(49, 0)
        )

        # Status chip in header
        mc = self._state.get("monitor_controller")
        status_text  = "🟢  DDC/CI Active" if (mc and mc.available) else "🔴  DDC/CI Offline"
        status_color = "#3FB950" if (mc and mc.available) else "#F85149"
        self._header_status = ctk.CTkLabel(
            header,
            text=status_text,
            font=ctk.CTkFont(family="Segoe UI", size=11),
            text_color=status_color,
            fg_color="#21262D",
            corner_radius=8,
        )
        self._header_status.pack(side="right", padx=20, pady=10)

        # Settings / always-on-top button
        self._aot_var = ctk.BooleanVar(
            value=self._state.get("settings", {}).get("window_always_on_top", False)
        )
        aot_btn = ctk.CTkCheckBox(
            header,
            text="Always on top",
            variable=self._aot_var,
            font=ctk.CTkFont(family="Segoe UI", size=11),
            text_color="#8B949E",
            checkmark_color=ACCENT,
            fg_color=ACCENT,
            border_color="#30363D",
            command=self._toggle_always_on_top,
        )
        aot_btn.pack(side="right", padx=(0, 16), pady=10)

        # ── Sidebar ──────────────────────────────────────────────────────
        self._sidebar = Sidebar(self, on_navigate=self._navigate)
        self._sidebar.grid(row=1, column=0, sticky="nsw")

        # Vertical separator
        ctk.CTkFrame(self, fg_color="#21262D", width=1).grid(
            row=1, column=0, sticky="nse"
        )

        # ── Content Area ─────────────────────────────────────────────────
        self._content = ctk.CTkFrame(self, fg_color=BG_MAIN, corner_radius=0)
        self._content.grid(row=1, column=1, sticky="nsew")
        self._content.columnconfigure(0, weight=1)
        self._content.rowconfigure(0, weight=1)

    # ── Navigation ────────────────────────────────────────────────────────

    def _navigate(self, page_id: str):
        if self._current_page == page_id:
            return

        # Hide current page
        if self._current_page and self._current_page in self._pages:
            self._pages[self._current_page].grid_remove()

        # Build page lazily on first visit
        if page_id not in self._pages:
            self._pages[page_id] = self._build_page(page_id)

        # Show page
        self._pages[page_id].grid(row=0, column=0, sticky="nsew")
        self._current_page = page_id
        self._sidebar.set_active(page_id)

        # Call refresh hook if available
        page = self._pages[page_id]
        if hasattr(page, "refresh"):
            page.refresh()

    def _build_page(self, page_id: str) -> ctk.CTkFrame:
        kwargs = dict(master=self._content, app_state=self._state)
        page_classes = {
            "dashboard": DashboardPage,
            "hardware":  HardwarePage,
            "display":   DisplayPage,
            "nightmode": NightModePage,
            "schedule":  SchedulePage,
            "info":      InfoPage,
        }
        cls = page_classes.get(page_id, DashboardPage)
        page = cls(**kwargs)
        page.grid(row=0, column=0, sticky="nsew")
        page.grid_remove()
        return page

    # ── Window Behaviour ──────────────────────────────────────────────────

    def _toggle_always_on_top(self):
        on_top = self._aot_var.get()
        self.attributes("-topmost", on_top)
        settings = self._state.get("settings", {})
        settings["window_always_on_top"] = on_top
        import config
        config.save_settings(settings)

    def _on_close(self):
        """Minimise to tray instead of quitting."""
        tray = self._state.get("tray")
        if tray:
            self.withdraw()
        else:
            self._quit()

    def show_window(self):
        self.deiconify()
        self.lift()
        self.focus_force()

    def _quit(self):
        # Stop background services
        sched = self._state.get("scheduler")
        if sched:
            sched.stop()
        tray = self._state.get("tray")
        if tray:
            tray.stop()
        self.destroy()
