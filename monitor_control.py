import threading
import time
from typing import Optional
class MonitorController:
    def __init__(self, monitor_index: int = 1):
        self.monitor_index = monitor_index
        self._monitor = None
        self._lock = threading.Lock()
        self._available = False
        self._name = "Unknown Monitor"
        self._caps: dict = {}
        self._refresh()
    def _refresh(self):
        try:
            import monitorcontrol
            monitors = monitorcontrol.get_monitors()
            if not monitors:
                self._available = False
                print("[MonitorControl] No DDC/CI monitors detected.")
                return
            idx = min(self.monitor_index, len(monitors) - 1)
            self._monitor = monitors[idx]
            with self._monitor:
                try:
                    self._caps = self._monitor.get_vcp_capabilities()
                    self._name = self._caps.get("model", "External Monitor")
                except Exception:
                    self._caps = {}
                    self._name = "External Monitor"
            self._available = True
            print(f"[MonitorControl] Connected to: {self._name}")
        except Exception as e:
            self._available = False
            print(f"[MonitorControl] DDC/CI unavailable: {e}")
    @property
    def available(self) -> bool:
        return self._available
    @property
    def monitor_name(self) -> str:
        return self._name
    def get_brightness(self) -> Optional[int]:
        try:
            import screen_brightness_control as sbc
            monitors = sbc.list_monitors()
            if len(monitors) > self.monitor_index:
                vals = sbc.get_brightness(display=self.monitor_index)
                if vals:
                    return vals[0]
        except Exception:
            pass
        if not self._available or self._monitor is None:
            return None
        try:
            with self._lock:
                with self._monitor:
                    return self._monitor.get_luminance()
        except Exception as e:
            print(f"[MonitorControl] get_brightness error: {e}")
            return None
    def set_brightness(self, value: int) -> bool:
        value = max(0, min(100, int(value)))
        try:
            import screen_brightness_control as sbc
            monitors = sbc.list_monitors()
            if len(monitors) > self.monitor_index:
                sbc.set_brightness(value, display=self.monitor_index)
                return True
        except Exception:
            pass
        if not self._available or self._monitor is None:
            return False
        try:
            with self._lock:
                with self._monitor:
                    self._monitor.set_luminance(value)
            return True
        except Exception as e:
            print(f"[MonitorControl] set_brightness error: {e}")
            return False
    def get_contrast(self) -> Optional[int]:
        if not self._available or self._monitor is None:
            return None
        try:
            with self._lock:
                with self._monitor:
                    return self._monitor.get_contrast()
        except Exception as e:
            print(f"[MonitorControl] get_contrast error: {e}")
            return None
    def set_contrast(self, value: int) -> bool:
        value = max(0, min(100, int(value)))
        if not self._available or self._monitor is None:
            return False
        try:
            with self._lock:
                with self._monitor:
                    self._monitor.set_contrast(value)
            return True
        except Exception as e:
            print(f"[MonitorControl] set_contrast error: {e}")
            return False
    def set_color_temperature(self, preset: str) -> bool:
        if not self._available or self._monitor is None:
            return False
        try:
            from monitorcontrol import ColorPreset
            preset_map = {
                "Warm":   ColorPreset.COLOR_TEMP_5000K,
                "Normal": ColorPreset.COLOR_TEMP_6500K,
                "Cool":   ColorPreset.COLOR_TEMP_7500K,
                "sRGB":   ColorPreset.COLOR_TEMP_6500K,
            }
            color_preset = preset_map.get(preset)
            if color_preset is None:
                return False
            with self._lock:
                with self._monitor:
                    self._monitor.set_color_preset(color_preset)
            return True
        except Exception as e:
            print(f"[MonitorControl] set_color_temperature error: {e}")
            return False
    def get_input_source(self) -> Optional[str]:
        if not self._available or self._monitor is None:
            return None
        try:
            with self._lock:
                with self._monitor:
                    src = self._monitor.get_input_source()
                    return str(src)
        except Exception as e:
            print(f"[MonitorControl] get_input_source error: {e}")
            return None
    def set_input_source(self, source_name: str) -> bool:
        if not self._available or self._monitor is None:
            return False
        try:
            from monitorcontrol import InputSource
            source_map = {
                "HDMI 1":      InputSource.HDMI1,
                "HDMI 2":      InputSource.HDMI2,
                "DisplayPort": InputSource.DP1,
                "VGA":         InputSource.VGA1,
            }
            src = source_map.get(source_name)
            if src is None:
                return False
            with self._lock:
                with self._monitor:
                    self._monitor.set_input_source(src)
            return True
        except Exception as e:
            print(f"[MonitorControl] set_input_source error: {e}")
            return False
    def turn_off(self) -> bool:
        if not self._available or self._monitor is None:
            return False
        try:
            from monitorcontrol import PowerMode
            with self._lock:
                with self._monitor:
                    self._monitor.set_power_mode(PowerMode.standby)  
            return True
        except Exception as e:
            print(f"[MonitorControl] turn_off error: {e}")
            return False
    def turn_on(self) -> bool:
        if not self._available or self._monitor is None:
            return False
        try:
            from monitorcontrol import PowerMode
            with self._lock:
                with self._monitor:
                    self._monitor.set_power_mode(PowerMode.on)  
            return True
        except Exception as e:
            print(f"[MonitorControl] turn_on error: {e}")
            return False
    def smooth_set_brightness(self, target: int, steps: int = 10, delay: float = 0.04):
        current = self.get_brightness() or 0
        def _animate():
            step = (target - current) / max(steps, 1)
            val = float(current)
            for _ in range(steps):
                val += step
                self.set_brightness(int(val))
                time.sleep(delay)
            self.set_brightness(target)
        threading.Thread(target=_animate, daemon=True).start()