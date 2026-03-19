"""Data models for job application automation."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Job:
    """
    Represents a single job posting with all relevant details.
    
    Attributes:
        title: Job position title
        company_name: Name of the hiring company
        company_description: Description of the company
        nature_of_business: Industry/business type
        company_website: Company website URL
        job_description: Full job description
        requirements: Job requirements
        submission_email: Email to submit application to
        apply_to_name: Name of hiring contact
        apply_to_job_title: Job title of hiring contact
        merged_info: Combined formatted job information
    """
    
    title: str
    company_name: str
    company_description: str
    nature_of_business: str
    company_website: str
    job_description: str
    requirements: str
    submission_email: str
    apply_to_name: str
    apply_to_job_title: str
    merged_info: str
    
    def is_valid(self) -> bool:
        """
        Check if job has minimum required information.
        
        Returns:
            True if job has valid content, False otherwise
        """
        return len(self.merged_info.strip()) > 20
    
    def get_formatted_display(self) -> str:
        """
        Get a formatted string representation for logging.
        
        Returns:
            Formatted job information string
        """
        return (
            f"Job: {self.title}\n"
            f"Company: {self.company_name}\n"
            f"Email: {self.submission_email}\n"
            f"Website: {self.company_website}"
        )


@dataclass
class EmailApplication:
    """
    Represents an email-based job application to be sent.
    
    Attributes:
        recipient_email: Email address to send to
        subject: Email subject line
        body: Formatted email body
        resume_choice: Resume file number (1-4)
        is_match: Whether AI determined this is a good fit
    """
    
    recipient_email: str
    subject: str
    body: str
    resume_choice: str
    is_match: bool = True
    
    def validate(self) -> bool:
        """
        Validate that all required email fields are present.
        
        Returns:
            True if all fields are valid, False otherwise
        """
        return (
            self.recipient_email 
            and "@" in self.recipient_email
            and self.subject 
            and self.body 
            and self.resume_choice in ["1", "2", "3", "4"]
        )
