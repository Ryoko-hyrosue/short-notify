"""System tray module"""

import os
import sys
import threading
from PIL import Image, ImageDraw
from pystray import Icon, Menu, MenuItem
from .startup import is_startup_enabled, enable_startup, disable_startup


def get_icon_path() -> str:
    """Get icon file path"""
    if getattr(sys, 'frozen', False):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    # Tray uses main icon
    icon_path = os.path.join(base_path, 'notify.png')
    return icon_path


class TrayIcon:
    """System tray icon manager"""

    def __init__(self, title: str = "ShortNotify", on_exit: callable = None, on_show_gui: callable = None):
        self.title = title
        self.on_exit = on_exit
        self.on_show_gui = on_show_gui
        self._icon = None
        self._running = False
        self._startup_enabled = is_startup_enabled()

    def _create_icon_image(self) -> Image.Image:
        """Create tray icon image"""
        icon_path = get_icon_path()

        # If icon file exists, load it directly
        if os.path.exists(icon_path):
            return Image.open(icon_path)

        # Otherwise create simple icon dynamically
        size = 64
        image = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        dc = ImageDraw.Draw(image)

        # Draw circular background
        dc.ellipse([8, 8, size-8, size-8], fill=(41, 128, 185, 255))

        # Draw notification symbol (exclamation mark)
        dc.rectangle([28, 18, 36, 38], fill=(255, 255, 255, 255))
        dc.ellipse([28, 42, 36, 50], fill=(255, 255, 255, 255))

        return image

    def _show_gui_callback(self, icon, item=None):
        """Open GUI callback"""
        if self.on_show_gui:
            self.on_show_gui()

    def _toggle_startup_callback(self, icon, item):
        """Toggle auto-start callback"""
        if self._startup_enabled:
            if disable_startup():
                self._startup_enabled = False
                self._update_menu()
        else:
            if enable_startup():
                self._startup_enabled = True
                self._update_menu()

    def _get_startup_text(self) -> str:
        """Get auto-start menu text"""
        return f"Auto-start on boot [{'X' if self._startup_enabled else ' '}]"

    def _update_menu(self):
        """Update menu"""
        if self._icon:
            self._icon.menu = Menu(
                MenuItem(self._get_startup_text(), self._toggle_startup_callback),
                MenuItem("Exit", self._exit_callback)
            )

    def _exit_callback(self, icon, item):
        """Exit callback"""
        self.stop()
        if self.on_exit:
            self.on_exit()

    def start(self):
        """Start tray icon"""
        self._icon = Icon(
            self.title,
            self._create_icon_image(),
            self.title,
            menu=Menu(
                MenuItem(self._get_startup_text(), self._toggle_startup_callback),
                MenuItem("Exit", self._exit_callback)
            )
        )

        # Set double-click callback
        self._icon.on_click = self._show_gui_callback

        self._running = True
        self._icon.run()

    def stop(self):
        """Stop tray icon"""
        self._running = False
        if self._icon:
            self._icon.stop()

    def run_detached(self):
        """Run tray in separate thread"""
        thread = threading.Thread(target=self.start, daemon=True)
        thread.start()
        return thread