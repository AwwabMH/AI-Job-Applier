"""
Coordinate finder tool for identifying UI element positions.

Run this script to find coordinates of UI elements when the interface layout changes.
Hover over elements and note the X, Y coordinates displayed.

Usage:
    python -m tools.find_coordinates
"""

import sys
from src.utils.coordinate_finder import CoordinateFinder


def main():
    """Run the coordinate finder tool."""
    finder = CoordinateFinder()
    finder.find_coordinates()


if __name__ == "__main__":
    main()
