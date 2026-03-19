"""Text processing utilities for email and job description handling."""

import re
from typing import List
from bs4 import BeautifulSoup


class TextProcessor:
    """
    Utility class for processing and formatting text for email applications.
    
    Handles HTML cleaning, email body formatting, and text normalization.
    """
    
    # Common email sign-offs to identify signature sections
    SIGN_OFFS = ["Best regards,", "Sincerely,", "Regards,", "Best,"]
    
    @staticmethod
    def clean_html(text: str) -> str:
        """
        Remove HTML tags and clean up whitespace/special entities.
        
        Args:
            text: HTML text to clean
            
        Returns:
            Cleaned plain text
        """
        if not text or not isinstance(text, str):
            return ""
        
        soup = BeautifulSoup(text, "html.parser")
        clean_text = soup.get_text(separator="\n")
        
        # Clean up whitespace while preserving structure
        return "\n".join(
            [line.strip() for line in clean_text.splitlines() if line.strip()]
        )
    
    @staticmethod
    def format_email_body(lines_list: List[str]) -> str:
        """
        Format email body by separating main content and signature.
        
        Identifies signature sections (starting from common sign-offs) and
        applies appropriate formatting to maintain professional structure.
        
        Args:
            lines_list: List of text lines from AI response
            
        Returns:
            Formatted email body with proper spacing
        """
        full_text = "\n".join(lines_list)
        split_index = -1
        
        # Find signature section start
        for sign_off in TextProcessor.SIGN_OFFS:
            idx = full_text.find(sign_off)
            if idx != -1:
                split_index = idx
                break
        
        if split_index != -1:
            # Separate main content and signature
            main_content = re.sub(
                r'\n+', '\n\n', full_text[:split_index].strip()
            )
            signature = re.sub(
                r'\n+', '\n', full_text[split_index:].strip()
            )
            return main_content + "\n\n" + signature
        
        # Fallback: normalize all newlines if no signature found
        return re.sub(r'\n+', '\n\n', full_text.strip())
    
    @staticmethod
    def remove_marker_lines(lines: List[str], marker: str = "#a") -> List[str]:
        """
        Remove lines containing a specific marker (e.g., AI padding).
        
        Args:
            lines: List of text lines
            marker: Marker string to filter out
            
        Returns:
            Filtered list of lines
        """
        return [
            line for line in lines 
            if line.strip() and not line.strip().startswith(marker)
        ]
    
    @staticmethod
    def extract_email(text: str) -> str:
        """
        Extract email address from text using regex.
        
        Args:
            text: Text containing an email address
            
        Returns:
            Extracted email address or empty string if not found
        """
        match = re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text)
        return match.group(0) if match else ""
    
    @staticmethod
    def extract_resume_number(text: str) -> str:
        """
        Extract resume choice number (1-4) from text.
        
        Args:
            text: Text containing resume number
            
        Returns:
            Resume number (1-4) or empty string if not found
        """
        match = re.search(r'[1-4]', text)
        return match.group(0) if match else ""
