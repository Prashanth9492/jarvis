import os
import json
from typing import List, Dict, Any, Callable
from core.skill import Skill

class SystemSkill(Skill):
    @property
    def name(self) -> str:
        return "system_skill"

    def get_tools(self) -> List[Dict[str, Any]]:
        return [
             {
                "type": "function",
                "function": {
                    "name": "set_volume",
                    "description": "Set system volume (0-100)",
                    "parameters": { "type": "object", "properties": { "level": {"type": "integer"} }, "required": ["level"] }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "open_app",
                    "description": "Open an application on the computer",
                    "parameters": { "type": "object", "properties": { "app_name": {"type": "string"} }, "required": ["app_name"] }
                }
            }
        ]

    def get_functions(self) -> Dict[str, Callable]:
        return {
            "set_volume": self.set_volume,
            "open_app": self.open_app
        }

    # Windows Volume Control using PyCaw
    def set_volume(self, level):
        try:
            # Import here to avoid loading on non-Windows dev environments if checked
            from ctypes import cast, POINTER
            from comtypes import CLSCTX_ALL
            from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
            
            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            volume = cast(interface, POINTER(IAudioEndpointVolume))
            
            # Clamp level between 0 and 100
            level = max(0, min(100, int(level)))
            scalar = level / 100.0
            volume.SetMasterVolumeLevelScalar(scalar, None)
            
            return json.dumps({"status": "success", "level": level})
        except ImportError:
             return json.dumps({"error": "PyCaw not installed or not on Windows"})
        except Exception as e:
            return json.dumps({"error": str(e)})

    # Windows App Launching
    def open_app(self, app_name):
        try:
            import subprocess
            
            # Common app mappings for Windows
            app_mappings = {
                "whatsapp": ["whatsapp:", os.path.expandvars(r"%LOCALAPPDATA%\WhatsApp\WhatsApp.exe")],
                "chrome": ["chrome", "chrome.exe"],
                "google chrome": ["chrome", "chrome.exe"],
                "edge": ["msedge", "msedge.exe"],
                "microsoft edge": ["msedge", "msedge.exe"],
                "firefox": ["firefox", "firefox.exe"],
                "notepad": ["notepad"],
                "calculator": ["calc"],
                "spotify": ["spotify:", "spotify.exe"],
                "vscode": ["code"],
                "visual studio code": ["code"],
                "explorer": ["explorer"],
                "file explorer": ["explorer"],
            }
            
            # Normalize app name
            app_lower = app_name.lower().strip()
            
            # Check if we have a mapping
            if app_lower in app_mappings:
                launch_cmds = app_mappings[app_lower]
                if not isinstance(launch_cmds, list):
                    launch_cmds = [launch_cmds]
                
                # Try each launch method
                for launch_cmd in launch_cmds:
                    try:
                        # Check if it's a file path
                        if os.path.exists(launch_cmd):
                            subprocess.Popen([launch_cmd], shell=False)
                            return json.dumps({"status": "success", "app": app_name})
                        else:
                            # Try as protocol or command
                            result = subprocess.Popen(f'start "" "{launch_cmd}"', shell=True)
                            return json.dumps({"status": "success", "app": app_name})
                    except:
                        continue
            else:
                # Try generic start command for unmapped apps
                subprocess.Popen(f'start "" "{app_name}"', shell=True)
            
            return json.dumps({"status": "success", "app": app_name})
        except Exception as e:
            return json.dumps({"error": str(e)})
