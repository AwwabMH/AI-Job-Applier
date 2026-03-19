"""Email service for sending job applications via SMTP."""

import os
import smtplib
from typing import Optional
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders


class EmailSender:
    """
    Handles email sending functionality with attachment support.
    
    Uses SMTP service to send formatted job application emails
    with resume attachments.
    """
    
    def __init__(self, email_user: str, email_password: str):
        """
        Initialize email sender with email service credentials.
        
        Note: Use app-specific password, not your main password.
        Generate credentials from your email provider.
        
        Args:
            email_user: Email address
            email_password: Email app-specific password
        """
        self.email_user = email_user
        self.email_password = email_password
        self.smtp_server = "smtp.email-service.com"
        self.smtp_port = 465
    
    def send_email(
        self,
        to_email: str,
        subject: str,
        body: str,
        attachment_filename: Optional[str] = None,
        attachment_path: Optional[str] = None
    ) -> bool:
        """
        Send email with optional attachment.
        
        Args:
            to_email: Recipient email address
            subject: Email subject line
            body: Email body text
            attachment_filename: Name of attachment file
            attachment_path: Full path to attachment file. If None, searches in current directory
            
        Returns:
            True if email sent successfully, False otherwise
        """
        try:
            msg = MIMEMultipart()
            msg['From'] = self.email_user
            msg['To'] = to_email
            msg['Subject'] = subject
            
            # Attach email body
            msg.attach(MIMEText(body, 'plain'))
            
            # Attach file if provided
            if attachment_filename:
                if attachment_path is None:
                    # Default to current directory
                    script_dir = os.path.dirname(os.path.abspath(__file__))
                    attachment_path = os.path.join(script_dir, attachment_filename)
                
                if os.path.exists(attachment_path):
                    self._attach_file(msg, attachment_filename, attachment_path)
                else:
                    print(f"⚠️  Attachment not found: {attachment_path}")
            
            # Send via Gmail SMTP
            return self._send_via_smtp(msg)
        
        except Exception as e:
            print(f"❌ Error preparing email: {e}")
            return False
    
    def _attach_file(
        self,
        msg: MIMEMultipart,
        filename: str,
        filepath: str
    ):
        """
        Attach a file to email message.
        
        Args:
            msg: Email message object
            filename: Name to display in attachment
            filepath: Full path to file
        """
        with open(filepath, "rb") as attachment:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(attachment.read())
            encoders.encode_base64(part)
            part.add_header(
                "Content-Disposition",
                f"attachment; filename= {filename}"
            )
            msg.attach(part)
    
    def _send_via_smtp(self, msg: MIMEMultipart) -> bool:
        """
        Send email through Gmail SMTP server.
        
        Args:
            msg: Email message to send
            
        Returns:
            True if successful, False otherwise
        """
        try:
            server = smtplib.SMTP_SSL(self.smtp_server, self.smtp_port)
            server.login(self.email_user, self.email_password)
            server.send_message(msg)
            server.quit()
            return True
        except smtplib.SMTPAuthenticationError:
            print("❌ SMTP Error: Authentication failed. Check your credentials.")
            return False
        except smtplib.SMTPException as e:
            print(f"❌ SMTP Error: {e}")
            return False
        except Exception as e:
            print(f"❌ Unexpected error during email send: {e}")
            return False
