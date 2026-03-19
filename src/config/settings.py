"""
Application settings and configuration management.

Loads environment variables from .env file and provides centralized
configuration access throughout the application.
"""

import os
from pathlib import Path
from dotenv import load_dotenv


class Settings:
    """
    Centralized settings management for the job application automation tool.
    
    Loads configuration from .env file with sensible defaults.
    All sensitive credentials are kept out of version control.
    """
    
    def __init__(self):
        """Initialize settings by loading from .env file."""
        # Load .env from project root
        env_path = Path(__file__).resolve().parent.parent.parent / ".env"
        load_dotenv(dotenv_path=env_path)
        
        # Email Configuration
        self.EMAIL_USER = os.getenv("EMAIL_USER", "")
        self.EMAIL_PASS = os.getenv("EMAIL_PASS", "")
        self.TEST_RECIPIENT = os.getenv("TEST_RECIPIENT", "")
        
        # Job Board Configuration
        self.PORTAL_COOKIE = os.getenv("PORTAL_COOKIE", "")
        self.PORTAL_XSRF_TOKEN = os.getenv("PORTAL_XSRF_TOKEN", "")
        
        # CSV/File Configuration
        self.CSV_PATH = os.getenv("CSV_PATH", "jobs_merged.csv")
        
        # Application Configuration
        self.JOBS_TO_PROCESS = int(os.getenv("JOBS_TO_PROCESS", "20"))
        self.AI_THINKING_TIME = int(os.getenv("AI_THINKING_TIME", "25"))
        self.DPI_SCALE_FACTOR = float(os.getenv("DPI_SCALE_FACTOR", "1.5"))
        
        # Resume File Mapping
        self.RESUME_FILES = {
            "1": os.getenv("RESUME_1_PATH", "Resume_Profile_1.pdf"),
            "2": os.getenv("RESUME_2_PATH", "Resume_Profile_2.pdf"),
            "3": os.getenv("RESUME_3_PATH", "Resume_Profile_3.pdf"),
            "4": os.getenv("RESUME_4_PATH", "Resume_Profile_4.pdf"),
        }
        
        # UI Coordinates for automation (scaled based on DPI)
        self._setup_ui_coordinates()
    
    def _setup_ui_coordinates(self):
        """
        Initialize UI automation coordinates.
        
        These are scaled coordinates for clicking specific UI elements
        in the job application workflow. Adjust these based on your browser
        and screen resolution.
        """
        # Base coordinates (before DPI scaling) (need to set for each user via coordinates_finder.py)
        self.UI_COORDS = {
            "NEW_TAB": (216, 17),
            "MODEL_MENU": (1570, 195),
            "TOP_MODEL": (1451, 294),
            "THINKING_MENU": (1569, 605),
            "MIN_THINKING": (1566, 637),
            "INSERT_BTN": (1128, 978),
            "INSERT_FILES": (1071, 827),
            "VIEW_FILES_WIN": (1638, 925),
            "RESUME_FOLDER": (93, 461),
            "ATTACH_BTN": (1530, 978),
            "TEXT_AREA_FIRST": (414, 867),
            "TEXT_AREA_SUBSEQUENT": (430, 931),
            "COPY_DROPDOWN": (1236, 169),
            "COPY_AS_TEXT": (1251, 261),
        }
    
    def get_scaled_coord(self, coord_name: str) -> tuple:
        """
        Get a UI coordinate scaled by the DPI scale factor.
        
        Args:
            coord_name: Name of the coordinate from UI_COORDS
            
        Returns:
            Tuple of (x, y) coordinates scaled by DPI factor
        """
        if coord_name not in self.UI_COORDS:
            raise ValueError(f"Coordinate '{coord_name}' not found")
        
        x, y = self.UI_COORDS[coord_name]
        return (int(x * self.DPI_SCALE_FACTOR), int(y * self.DPI_SCALE_FACTOR))
    
    def validate(self) -> bool:
        """
        Validate that all required settings are configured.
        
        Returns:
            True if all required settings are present, False otherwise
        """
        required_fields = [
            ("EMAIL_USER", self.EMAIL_USER),
            ("EMAIL_PASS", self.EMAIL_PASS),
            ("PORTAL_COOKIE", self.PORTAL_COOKIE),
            ("PORTAL_XSRF_TOKEN", self.PORTAL_XSRF_TOKEN),
        ]
        
        for field_name, value in required_fields:
            if not value:
                print(f"⚠️  Missing required setting: {field_name}")
                return False
        
        return True
