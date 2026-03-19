"""UI automation controller for Windows-based interactions."""

import time
import win32api
import win32con
import pyautogui
from typing import Tuple
from src.config import Settings


class UIController:
    """
    Manages UI automation for Windows environment using win32 API and pyautogui.
    
    Handles mouse clicks, keyboard input, and screen interactions with DPI scaling.
    """
    
    def __init__(self, settings: Settings):
        """
        Initialize UI controller with configuration.
        
        Args:
            settings: Application settings instance
        """
        self.settings = settings
        self.scale_factor = settings.DPI_SCALE_FACTOR
    
    def click(self, coord_name: str, delay_after: float = 0.1):
        """
        Click at a named coordinate with DPI scaling.
        
        Args:
            coord_name: Name of the UI coordinate from settings
            delay_after: Delay in seconds after clicking
        """
        x, y = self.settings.get_scaled_coord(coord_name)
        self._win32_click((x, y), delay_after)
    
    def click_direct(self, coords: Tuple[int, int], delay_after: float = 0.1):
        """
        Click at specific (x, y) coordinates with DPI scaling.
        
        Args:
            coords: Tuple of (x, y) coordinates
            delay_after: Delay in seconds after clicking
        """
        x = int(coords[0] * self.scale_factor)
        y = int(coords[1] * self.scale_factor)
        self._win32_click((x, y), delay_after)
    
    def _win32_click(self, coords: Tuple[int, int], delay_after: float = 0.1):
        """
        Perform win32 API click operation.
        
        Using native Windows API for reliable clicking even with scaling.
        
        Args:
            coords: Tuple of (x, y) coordinates
            delay_after: Delay in seconds after operation
        """
        x, y = coords
        win32api.SetCursorPos((x, y))
        time.sleep(0.1)
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, x, y, 0, 0)
        time.sleep(0.05)
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, x, y, 0, 0)
        time.sleep(delay_after)
    
    def type_text(self, text: str, delay_between_chars: float = 0.01):
        """
        Type text character by character.
        
        Args:
            text: Text to type
            delay_between_chars: Delay between characters
        """
        pyautogui.write(text, interval=delay_between_chars)
    
    def press_key(self, key: str):
        """
        Press a keyboard key.
        
        Args:
            key: Key name (e.g., 'enter', 'escape')
        """
        pyautogui.press(key)
    
    def hotkey(self, *args):
        """
        Press hotkey combination (e.g., Ctrl+C).
        
        Args:
            *args: Key sequence (e.g., 'ctrl', 'v')
        """
        pyautogui.hotkey(*args)
    
    def scroll(self, amount: int, delay_after: float = 1):
        """
        Scroll the mouse wheel.
        
        Args:
            amount: Number of scroll units (negative = down)
            delay_after: Delay after scrolling
        """
        pyautogui.scroll(amount)
        time.sleep(delay_after)
    
    def set_cursor_pos(self, coords: Tuple[int, int]):
        """
        Set cursor position without clicking.
        
        Args:
            coords: Tuple of (x, y) coordinates
        """
        x = int(coords[0] * self.scale_factor)
        y = int(coords[1] * self.scale_factor)
        win32api.SetCursorPos((x, y))
    
    def wait(self, seconds: float):
        """
        Wait for specified duration.
        
        Args:
            seconds: Number of seconds to wait
        """
        time.sleep(seconds)
