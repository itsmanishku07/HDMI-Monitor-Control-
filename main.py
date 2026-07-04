"""
main.py — Monitor Control Pro entry point.
Initialises all core services and launches the CustomTkinter UI.
"""

import sys
import threading
import display_settings as ds

import config
from monitor_control import MonitorController
from night_mode      import NightModeController
from scheduler       import BrightnessScheduler
from tray            import TrayManager
from ui.app          import App


def main():
    print("=" * 60)
    print("  Monitor Control Pro  v1.0.0")
    print("=" * 60)

    # ── Load persisted settings ──────────────────────────────────────────
    settings = config.load_settings()
    monitor_idx = settings.get("target_monitor_index", 1)
    print(f"[Main] Target monitor index: {monitor_idx}")

    # ── Detect connected monitors ────────────────────────────────────────
    all_monitors = ds.get_all_monitors()
    print(f"[Main] Detected {len(all_monitors)} monitor(s):")
    for m in all_monitors:
        flag = " <- target" if m["index"] == monitor_idx else ""
        print(f"       [{m['index']}] {m['friendly']}  {m['width']}x{m['height']}@{m['refresh']}Hz{flag}")

    display_info = ds.get_monitor_info(monitor_idx) or {}

    # ── Initialise DDC/CI monitor controller ─────────────────────────────
    print("[Main] Initialising DDC/CI controller...")
    mc = MonitorController(monitor_index=monitor_idx)

    # ── Initialise night mode ─────────────────────────────────────────────
    nm = NightModeController(monitor_index=monitor_idx)
    if settings.get("night_mode_enabled"):
        nm.enable_night_mode(settings.get("night_mode_intensity", 40))

    # ── Initialise scheduler ─────────────────────────────────────────────
    def _set_brightness(val: int):
        mc.set_brightness(val)

    scheduler = BrightnessScheduler(set_brightness_fn=_set_brightness)
    scheduler.load_entries(settings.get("schedule_entries", []))
    if settings.get("auto_schedule_enabled"):
        scheduler.start()

    # ── Build shared app_state ────────────────────────────────────────────
    app_state = {
        "settings":          settings,
        "monitor_controller": mc,
        "night_mode":        nm,
        "scheduler":         scheduler,
        "display_info":      display_info,
        "tray":              None,   # filled in after App is created
    }

    # ── Create the main window ────────────────────────────────────────────
    app = App(app_state)

    # ── System tray ───────────────────────────────────────────────────────
    tray = TrayManager(
        show_window_fn      = app.show_window,
        quit_fn             = app._quit,
        set_brightness_fn   = _set_brightness,
        toggle_night_mode_fn= lambda: (
            nm.enable_night_mode(40) if not nm.is_night_mode_on else nm.disable_night_mode()
        ),
    )
    app_state["tray"] = tray

    if settings.get("minimize_to_tray", True):
        tray.start()

    # ── Apply persisted settings to hardware ──────────────────────────────
    def _apply_initial_settings():
        """Run in background to avoid blocking the UI startup."""
        if mc.available:
            br = settings.get("brightness", 70)
            mc.set_brightness(br)
        # Restore night mode state
        if nm.is_night_mode_on:
            nm.apply_color_temperature_gamma(settings.get("color_temperature", "Normal"))

    threading.Thread(target=_apply_initial_settings, daemon=True).start()

    # ── Save settings on clean exit ───────────────────────────────────────
    def _on_exit():
        try:
            settings["auto_schedule_enabled"] = scheduler.is_running
            settings["schedule_entries"]      = scheduler.serialize_entries()
            settings["night_mode_enabled"]    = nm.is_night_mode_on
            settings["night_mode_intensity"]  = nm.intensity
            config.save_settings(settings)
            print("[Main] Settings saved.")
        except Exception as e:
            print(f"[Main] Error saving settings on exit: {e}")

    app.protocol("WM_DELETE_WINDOW", lambda: (_on_exit(), app._on_close()))

    print("[Main] Starting UI...")
    app.mainloop()
    _on_exit()
    print("[Main] Goodbye!")


if __name__ == "__main__":
    main()
