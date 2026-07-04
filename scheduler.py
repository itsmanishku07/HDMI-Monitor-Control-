"""
scheduler.py — Auto brightness scheduler.
Runs a background thread that adjusts brightness at specified times.
"""

import threading
import time
from datetime import datetime
from typing import List, Dict, Callable, Optional


class ScheduleEntry:
    """A single time-based brightness rule."""

    def __init__(self, hour: int, minute: int, brightness: int, label: str = ""):
        self.hour = hour
        self.minute = minute
        self.brightness = brightness
        self.label = label or f"{hour:02d}:{minute:02d}"

    def to_dict(self) -> Dict:
        return {
            "hour": self.hour,
            "minute": self.minute,
            "brightness": self.brightness,
            "label": self.label,
        }

    @classmethod
    def from_dict(cls, d: Dict) -> "ScheduleEntry":
        return cls(d["hour"], d["minute"], d["brightness"], d.get("label", ""))

    def __repr__(self):
        return f"ScheduleEntry({self.label!r}, {self.brightness}%)"


class BrightnessScheduler:
    """Background scheduler that adjusts monitor brightness by time of day."""

    def __init__(self, set_brightness_fn: Callable[[int], None]):
        self._set_brightness = set_brightness_fn
        self._entries: List[ScheduleEntry] = []
        self._enabled = False
        self._thread: Optional[threading.Thread] = None
        self._last_applied: Optional[ScheduleEntry] = None
        self._stop_event = threading.Event()

    def load_entries(self, raw: List[Dict]):
        self._entries = [ScheduleEntry.from_dict(e) for e in raw]

    def get_entries(self) -> List[ScheduleEntry]:
        return list(self._entries)

    def add_entry(self, hour: int, minute: int, brightness: int, label: str = ""):
        entry = ScheduleEntry(hour, minute, brightness, label)
        self._entries.append(entry)
        self._entries.sort(key=lambda e: (e.hour, e.minute))

    def remove_entry(self, index: int):
        if 0 <= index < len(self._entries):
            self._entries.pop(index)

    def start(self):
        if self._enabled:
            return
        self._enabled = True
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        print("[Scheduler] Started")

    def stop(self):
        self._enabled = False
        self._stop_event.set()
        print("[Scheduler] Stopped")

    def _get_active_entry(self) -> Optional[ScheduleEntry]:
        """Find the most recent schedule entry that should currently be active."""
        now = datetime.now()
        current_minutes = now.hour * 60 + now.minute
        best = None
        for entry in sorted(self._entries, key=lambda e: e.hour * 60 + e.minute):
            entry_minutes = entry.hour * 60 + entry.minute
            if entry_minutes <= current_minutes:
                best = entry
        return best

    def _run(self):
        while not self._stop_event.is_set():
            try:
                entry = self._get_active_entry()
                if entry and entry != self._last_applied:
                    print(f"[Scheduler] Applying: {entry}")
                    self._set_brightness(entry.brightness)
                    self._last_applied = entry
            except Exception as e:
                print(f"[Scheduler] Error: {e}")
            self._stop_event.wait(timeout=30)  # check every 30 seconds

    @property
    def is_running(self) -> bool:
        return self._enabled

    def serialize_entries(self) -> List[Dict]:
        return [e.to_dict() for e in self._entries]
