"""
config.py — Persistent settings management for Monitor Control Pro.
Loads/saves user preferences to settings.json.
"""

import json
import os
from pathlib import Path

SETTINGS_FILE = Path(__file__).parent / "settings.json"

DEFAULT_SETTINGS = {
    "brightness": 70,
    "contrast": 50,
    "sharpness": 50,
    "color_temperature": "Normal",
    "night_mode_enabled": False,
    "night_mode_intensity": 40,
    "eye_care_enabled": False,
    "auto_schedule_enabled": False,
    "schedule_entries": [],
    "active_preset": "Default",
    "presets": {
        "Default": {"brightness": 70, "contrast": 50, "sharpness": 50, "color_temp": "Normal"},
        "Gaming":  {"brightness": 90, "contrast": 70, "sharpness": 80, "color_temp": "Cool"},
        "Movie":   {"brightness": 60, "contrast": 60, "sharpness": 40, "color_temp": "Warm"},
        "Work":    {"brightness": 55, "contrast": 50, "sharpness": 50, "color_temp": "Normal"},
    },
    "window_always_on_top": False,
    "minimize_to_tray": True,
    "hotkeys_enabled": True,
    "target_monitor_index": 1,   # 0 = primary (laptop), 1 = secondary (Acer)
}


def load_settings() -> dict:
    """Load settings from disk, filling in missing keys from defaults."""
    if not SETTINGS_FILE.exists():
        save_settings(DEFAULT_SETTINGS)
        return dict(DEFAULT_SETTINGS)
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            stored = json.load(f)
        # Merge: keep stored values, fill missing with defaults
        merged = dict(DEFAULT_SETTINGS)
        merged.update(stored)
        # Ensure nested presets are also merged
        merged["presets"] = {**DEFAULT_SETTINGS["presets"], **stored.get("presets", {})}
        return merged
    except (json.JSONDecodeError, OSError):
        return dict(DEFAULT_SETTINGS)


def save_settings(settings: dict) -> None:
    """Write current settings dict to disk."""
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(settings, f, indent=2)
    except OSError as e:
        print(f"[Config] Failed to save settings: {e}")


def get(key: str, default=None):
    """Quick helper — load settings and return a single key."""
    return load_settings().get(key, default)
