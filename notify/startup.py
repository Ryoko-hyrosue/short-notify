"""Auto-start on boot module"""

import os
import sys
import platform
from pathlib import Path


def get_startup_folder() -> Path:
    """Get Windows startup folder path"""
    startup = Path(os.environ.get('APPDATA', '')) / 'Microsoft' / 'Windows' / 'Start Menu' / 'Programs' / 'Startup'
    return startup


def get_exe_path() -> str:
    """Get current executable path"""
    if getattr(sys, 'frozen', False):
        # PyInstaller packaged exe
        return sys.executable
    else:
        # Development environment, return script path
        return os.path.abspath(sys.argv[0])


def is_startup_enabled() -> bool:
    """Check if auto-start is enabled"""
    startup_folder = get_startup_folder()
    exe_path = get_exe_path()

    # Check for shortcut or script in startup folder
    startup_name = "ShortNotify.lnk"
    startup_script = startup_folder / startup_name

    # Simplified check: just check if file exists
    return startup_script.exists()


def enable_startup() -> bool:
    """Enable auto-start on boot"""
    try:
        startup_folder = get_startup_folder()
        exe_path = get_exe_path()

        startup_name = "ShortNotify.lnk"
        startup_path = startup_folder / startup_name

        if getattr(sys, 'frozen', False):
            # Packaged exe, create shortcut
            import subprocess
            # Use PowerShell to create shortcut
            ps_script = f'''
$WshShell = New-Object -ComObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut("{startup_path}")
$Shortcut.TargetPath = "{exe_path}"
$Shortcut.Save()
'''
            subprocess.run(['powershell', '-Command', ps_script], check=True)
        else:
            # Development environment, create startup script
            bat_content = f'''@echo off
start "" pythonw "{exe_path}"
'''
            bat_path = startup_folder / "ShortNotify.bat"
            with open(bat_path, 'w', encoding='utf-8') as f:
                f.write(bat_content)

        return True
    except Exception as e:
        print(f"Failed to enable auto-start: {e}")
        return False


def disable_startup() -> bool:
    """Disable auto-start on boot"""
    try:
        startup_folder = get_startup_folder()

        # Delete shortcut or startup script
        startup_name = "ShortNotify.lnk"
        startup_path = startup_folder / startup_name
        bat_path = startup_folder / "ShortNotify.bat"

        if startup_path.exists():
            startup_path.unlink()

        if bat_path.exists():
            bat_path.unlink()

        return True
    except Exception as e:
        print(f"Failed to disable auto-start: {e}")
        return False