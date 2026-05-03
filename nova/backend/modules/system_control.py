"""System Control Module - Handles OS-level operations."""

import os
import platform
import subprocess
from typing import Optional

import psutil


class SystemController:
    """Controls system operations like shutdown, restart, volume, etc."""

    def __init__(self):
        self.os_type = platform.system().lower()

    def open_application(self, app_name: str) -> dict:
        """Open an application by name.

        Args:
            app_name: Name of the application to open

        Returns:
            dict with 'success' and 'message'
        """
        app_map = self._get_app_map()
        app_key = app_name.lower().strip()

        # Try direct match first
        command = app_map.get(app_key)

        # Try partial match
        if not command:
            for key, cmd in app_map.items():
                if key in app_key or app_key in key:
                    command = cmd
                    break

        if not command:
            # Try to open directly
            command = app_key

        try:
            if self.os_type == "windows":
                os.startfile(command)
            elif self.os_type == "darwin":
                subprocess.Popen(["open", "-a", command])
            else:  # Linux
                subprocess.Popen(
                    [command], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
                )
            return {"success": True, "message": f"Opened {app_name}"}
        except (OSError, FileNotFoundError):
            return {"success": False, "message": f"Could not open {app_name}"}

    def close_application(self, app_name: str) -> dict:
        """Close an application by name."""
        app_key = app_name.lower().strip()
        for proc in psutil.process_iter(["name"]):
            try:
                if app_key in proc.info["name"].lower():
                    proc.terminate()
                    return {"success": True, "message": f"Closed {app_name}"}
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return {"success": False, "message": f"Could not find {app_name}"}

    def shutdown(self, delay: int = 0) -> dict:
        """Shutdown the computer."""
        try:
            if self.os_type == "windows":
                os.system(f"shutdown /s /t {delay}")
            elif self.os_type == "darwin":
                os.system(f"sudo shutdown -h +{delay // 60}")
            else:
                os.system(f"shutdown -h +{delay // 60}")
            return {"success": True, "message": "Shutting down..."}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def restart(self) -> dict:
        """Restart the computer."""
        try:
            if self.os_type == "windows":
                os.system("shutdown /r /t 0")
            elif self.os_type == "darwin":
                os.system("sudo shutdown -r now")
            else:
                os.system("shutdown -r now")
            return {"success": True, "message": "Restarting..."}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def get_battery_status(self) -> dict:
        """Get battery status."""
        battery = psutil.sensors_battery()
        if battery is None:
            return {"success": True, "percent": 100, "plugged": True, "message": "No battery detected (desktop)"}
        return {
            "success": True,
            "percent": battery.percent,
            "plugged": battery.power_plugged,
            "time_left": battery.secsleft if battery.secsleft != psutil.POWER_TIME_UNLIMITED else -1,
            "message": f"Battery: {battery.percent}% {'(Charging)' if battery.power_plugged else ''}",
        }

    def adjust_volume(self, direction: str, amount: int = 10) -> dict:
        """Adjust system volume.

        Args:
            direction: 'up' or 'down'
            amount: Volume change percentage
        """
        try:
            if self.os_type == "windows":
                # Use nircmd on Windows
                if direction == "up":
                    os.system(f"nircmd changesysvolume {amount * 655}")
                else:
                    os.system(f"nircmd changesysvolume -{amount * 655}")
            elif self.os_type == "darwin":
                current = subprocess.check_output(
                    ["osascript", "-e", "output volume of (get volume settings)"]
                ).decode().strip()
                new_vol = int(current) + (amount if direction == "up" else -amount)
                new_vol = max(0, min(100, new_vol))
                os.system(f"osascript -e 'set volume output volume {new_vol}'")
            else:  # Linux
                sign = "+" if direction == "up" else "-"
                os.system(f"amixer -D pulse sset Master {amount}%{sign}")
            return {"success": True, "message": f"Volume {'increased' if direction == 'up' else 'decreased'}"}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def get_system_info(self) -> dict:
        """Get system information."""
        return {
            "os": platform.system(),
            "os_version": platform.version(),
            "processor": platform.processor(),
            "cpu_percent": psutil.cpu_percent(interval=1),
            "memory": {
                "total": psutil.virtual_memory().total // (1024 ** 3),
                "used": psutil.virtual_memory().used // (1024 ** 3),
                "percent": psutil.virtual_memory().percent,
            },
            "disk": {
                "total": psutil.disk_usage("/").total // (1024 ** 3),
                "used": psutil.disk_usage("/").used // (1024 ** 3),
                "percent": psutil.disk_usage("/").percent,
            },
        }

    def _get_app_map(self) -> dict:
        """Get platform-specific application command mapping."""
        if self.os_type == "windows":
            return {
                "chrome": "chrome",
                "google chrome": "chrome",
                "firefox": "firefox",
                "notepad": "notepad",
                "calculator": "calc",
                "file explorer": "explorer",
                "vs code": "code",
                "vscode": "code",
                "terminal": "cmd",
                "command prompt": "cmd",
                "powershell": "powershell",
                "spotify": "spotify",
                "music": "spotify",
            }
        elif self.os_type == "darwin":
            return {
                "chrome": "Google Chrome",
                "google chrome": "Google Chrome",
                "firefox": "Firefox",
                "safari": "Safari",
                "vs code": "Visual Studio Code",
                "vscode": "Visual Studio Code",
                "terminal": "Terminal",
                "finder": "Finder",
                "music": "Music",
                "spotify": "Spotify",
                "calculator": "Calculator",
            }
        else:  # Linux
            return {
                "chrome": "google-chrome",
                "google chrome": "google-chrome",
                "firefox": "firefox",
                "vs code": "code",
                "vscode": "code",
                "terminal": "gnome-terminal",
                "file manager": "nautilus",
                "files": "nautilus",
                "calculator": "gnome-calculator",
                "music": "rhythmbox",
                "spotify": "spotify",
                "text editor": "gedit",
            }
