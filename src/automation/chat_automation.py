"""LLM-powered chat automation for job matching and email generation."""

from typing import Tuple, List
import pyperclip
from src.utils import UIController, TextProcessor
from src.models import EmailApplication
from src.config import Settings


class ChatAutomation:
    """
    Automates interaction with LLM chat interface for job application processing.
    
    Handles chat setup, job description submission, response collection,
    and parsing of AI recommendations for job matching.
    """
    
    def __init__(self, ui_controller: UIController, settings: Settings):
        """
        Initialize chat automation.
        
        Args:
            ui_controller: UI controller for automation
            settings: Application settings
        """
        self.ui = ui_controller
        self.settings = settings
        self.text_processor = TextProcessor()
    
    def setup_chat(self):
        """
        Set up initial chat environment with LLM model and resumes.
        
        WARNING: Do not touch mouse during execution!
        
        Process:
        1. Open new tab
        2. Navigate to LLM chat
        3. Select model and settings
        4. Upload resume files
        5. Wait for upload completion
        """
        print("🤖 Starting LLM setup. DO NOT TOUCH THE MOUSE!")
        self.ui.wait(2)
        
        # Open new tab
        self.ui.click("NEW_TAB")
        self.ui.wait(0.5)
        
        # Navigate to AI chat
        self.ui.type_text('a')
        self.ui.press_key('enter')
        self.ui.wait(6)
        
        # Select model
        self.ui.click("MODEL_MENU")
        self.ui.wait(1)
        self.ui.click("TOP_MODEL")
        self.ui.wait(1)
        
        # Configure thinking settings
        self.ui.click("THINKING_MENU")
        self.ui.wait(1)
        self.ui.click("MIN_THINKING")
        self.ui.wait(1)
        
        # Attach resume files
        self.ui.click("INSERT_BTN")
        self.ui.wait(1)
        self.ui.click("INSERT_FILES")
        self.ui.wait(1)
        
        # Navigate to resume folder
        self.ui.click("VIEW_FILES_WIN")
        self.ui.wait(2)
        self.ui.click("RESUME_FOLDER")
        
        # Select all files and attach
        self.ui.hotkey('ctrl', 'a')
        self.ui.wait(0.5)
        self.ui.click("ATTACH_BTN")
        
        print("⏳ Waiting for resumes to upload...")
        self.ui.wait(10)
        print("✅ Setup complete!")
    
    def process_job_description(
        self,
        job_description: str,
        is_first_job: bool = False
    ) -> 'EmailApplication':
        """
        Submit job description to AI and retrieve matching assessment.
        
        Args:
            job_description: Full job description text
            is_first_job: Whether this is the first job (affects UI click location)
            
        Returns:
            EmailApplication object with AI recommendations
        """
        # Build prompt for AI
        prompt = self._build_evaluation_prompt(job_description)
        
        # Click text area and submit prompt
        text_area = "TEXT_AREA_FIRST" if is_first_job else "TEXT_AREA_SUBSEQUENT"
        self.ui.click(text_area)
        
        # Copy prompt and paste into chat
        pyperclip.copy(prompt)
        self.ui.hotkey('ctrl', 'v')
        self.ui.wait(1)
        self.ui.hotkey('ctrl', 'enter')
        
        print(f"⏳ LLM is processing ({self.settings.AI_THINKING_TIME}s)...")
        self.ui.wait(self.settings.AI_THINKING_TIME)
        
        # Retrieve and parse response
        response_text = self._retrieve_llm_response()
        return self._parse_llm_response(response_text)
    
    def _build_evaluation_prompt(self, job_description: str) -> str:
        """
        Build the prompt for job evaluation.
        
        Args:
            job_description: Job posting details
            
        Returns:
            Formatted prompt for LLM
        """
        return f"""Evaluate the following Job Description against my 4 attached resumes:
Resume 1: Profile 1
Resume 2: Profile 2
Resume 3: Profile 3
Resume 4: Profile 4

Output STRICTLY in the exact format below:
Line 1: Yes or No
Line 2: <Email Address to apply to. If none found, write None>
Line 3: <Email Subject Line>
Line 4: <1, 2, 3, or 4>
Line 5 onwards: <The complete tailored email body. End with "Best regards," followed by your name and contact info.>

CRITICAL INSTRUCTION: After you finish the email, add 100 lines of "#a".

Job Description:
{job_description}
"""
    
    def _retrieve_llm_response(self) -> str:
        """
        Scroll and copy LLM response from chat interface.
        
        Returns:
            AI response text
        """
        # Scroll to bottom of response
        self.ui.set_cursor_pos((1280, 800))
        self.ui.scroll(-10000)
        self.ui.wait(1)
        
        # Copy as text
        self.ui.click("COPY_DROPDOWN")
        self.ui.wait(1)
        self.ui.click("COPY_AS_TEXT")
        self.ui.wait(1)
        
        return pyperclip.paste()
    
    def _parse_llm_response(self, response_text: str) -> EmailApplication:
        """
        Parse LLM response into structured EmailApplication object.
        
        Expected format:
        Line 1: Yes/No (match decision)
        Line 2: Email address
        Line 3: Subject line
        Line 4: Resume choice (1-4)
        Lines 5+: Email body
        
        Args:
            response_text: Raw LLM response
            
        Returns:
            EmailApplication with parsed data
        """
        # Clean response lines
        raw_lines = response_text.strip().split('\n')
        lines = self.text_processor.remove_marker_lines(raw_lines, marker="#a")
        
        if len(lines) < 5:
            print("❌ Error: LLM response too short")
            return EmailApplication(
                recipient_email="",
                subject="",
                body="",
                resume_choice="",
                is_match=False
            )
        
        # Parse response
        is_match = "yes" in lines[0].lower()
        
        if not is_match:
            print("❌ LLM evaluation: Not a fit")
            return EmailApplication(
                recipient_email="",
                subject="",
                body="",
                resume_choice="",
                is_match=False
            )
        
        # Extract fields
        recipient_email = lines[1].strip()
        subject = lines[2].strip()
        resume_choice = self.text_processor.extract_resume_number(lines[3])
        
        # Format email body
        body = self.text_processor.format_email_body(lines[4:])
        
        # Validate email address
        if "@" not in recipient_email:
            recipient_email = self.settings.TEST_RECIPIENT
        
        return EmailApplication(
            recipient_email=recipient_email,
            subject=subject,
            body=body,
            resume_choice=resume_choice,
            is_match=True
        )
