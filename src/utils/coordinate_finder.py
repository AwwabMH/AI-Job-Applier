"""Utility to find and record UI element coordinates."""

import time
import win32api


class CoordinateFinder:
    """
    Helper utility to identify and record UI element coordinates.
    
    Use this tool when UI elements change position due to screen resolution
    or browser scaling changes. Hover over UI elements and record their coordinates.
    """
    
    @staticmethod
    def find_coordinates():
        """
        Continuously display mouse cursor position.
        
        Press Ctrl+C to stop. Use the displayed coordinates to update
        the Settings.UI_COORDS dictionary.
        """
        print("🎯 Coordinate Finder - Hover over UI elements")
        print("Press Ctrl+C to stop\n")
        
        try:
            while True:
                x, y = win32api.GetCursorPos()
                # Extra spaces prevent previous long numbers from overlapping
                print(f"X: {x}, Y: {y}          ", end="\r")
                time.sleep(0.5)
        except KeyboardInterrupt:
            print("\n✅ Done")
