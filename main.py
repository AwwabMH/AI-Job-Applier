"""
Job Application Automation - Main Entry Point

Automated job application system that:
1. Scrapes job postings from career portal
2. Uses LLM to evaluate job fit against multiple resume types
3. Generates tailored cover emails
4. Sends applications directly to employers

SETUP REQUIRED:
1. Copy .env.example to .env
2. Fill in all required credentials (see .env.example)
3. Update UI coordinates if needed (run: python -m tools.find_coordinates)
4. Run: pip install -r requirements.txt

USAGE:
    python main.py [--scrape-only] [--jobs N]

OPTIONS:
    --scrape-only  Only scrape jobs, don't process applications
    --jobs N       Process N jobs (default: 20)
"""

import sys
import argparse
import pandas as pd
import ctypes
import os
from pathlib import Path

from src.config import Settings
from src.scraper import JobScraper
from src.automation import ChatAutomation
from src.email_service import EmailSender
from src.utils import UIController
from src.models import Job


def setup_environment():
    """
    Initialize and validate application environment.
    
    Returns:
        Settings: Application settings instance
        
    Raises:
        SystemExit: If validation fails
    """
    # Fix Windows DPI scaling
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass
    
    # Load and validate settings
    settings = Settings()
    
    if not settings.validate():
        print("\n❌ Configuration incomplete!")
        print("Please configure .env file with required settings.")
        print("Use .env.example as a template.\n")
        sys.exit(1)
    
    return settings


def scrape_jobs(settings: Settings, output_filename: str = "jobs_merged.csv") -> pd.DataFrame:
    """
    Scrape job listings from career portal.
    
    Args:
        settings: Application settings
        output_filename: Output CSV filename
        
    Returns:
        DataFrame with job listings
    """
    print("\n" + "="*50)
    print("📥 SCRAPING JOBS")
    print("="*50)
    
    scraper = JobScraper(settings.PORTAL_COOKIE, settings.PORTAL_XSRF_TOKEN)
    df = scraper.fetch_jobs(total_jobs_needed=settings.JOBS_TO_PROCESS)
    
    if df.empty:
        print("❌ No jobs to process")
        sys.exit(1)
    
    scraper.save_to_csv(df, output_filename)
    print(f"✅ Found {len(df)} jobs")
    
    return df


def process_jobs(
    settings: Settings,
    df: pd.DataFrame,
    max_jobs: int,
    skip_chat_setup: bool = False
):
    """
    Process job listings and send applications via email.
    
    Args:
        settings: Application settings
        df: DataFrame containing job listings
        max_jobs: Maximum number of jobs to process
        skip_chat_setup: Skip AI chat setup (for testing)
    """
    print("\n" + "="*50)
    print("🤖 PROCESSING APPLICATIONS")
    print("="*50)
    
    # Initialize automation components
    ui_controller = UIController(settings)
    chat_automation = ChatAutomation(ui_controller, settings)
    email_sender = EmailSender(settings.EMAIL_USER, settings.EMAIL_PASS)
    
    # Setup chat on first run
    if not skip_chat_setup:
        chat_automation.setup_chat()
    
    # Process jobs
    jobs_processed = 0
    jobs_matched = 0
    
    for idx, row in df.head(max_jobs).iterrows():
        job_description = str(row.get('merged_info', ''))
        
        # Skip empty entries
        if len(job_description) < 20:
            continue
        
        jobs_processed += 1
        print(f"\n--- 🤖 Processing Job {jobs_processed}/{max_jobs} ---")
        
        # Get AI evaluation
        application = chat_automation.process_job_description(
            job_description,
            is_first_job=(idx == 0)
        )
        
        if not application.is_match:
            print("→ Not a fit")
            continue
        
        # Send application
        jobs_matched += 1
        resume_file = settings.RESUME_FILES.get(application.resume_choice)
        
        if not resume_file:
            print(f"❌ Invalid resume choice: {application.resume_choice}")
            continue
        
        print(f"✅ MATCH! Sending Resume {application.resume_choice} to {application.recipient_email}")
        
        success = email_sender.send_email(
            to_email=application.recipient_email,
            subject=application.subject,
            body=application.body,
            attachment_filename=resume_file
        )
        
        if success:
            print("📧 Email sent successfully!")
        else:
            print("❌ Email failed to send")
        
        # Brief delay between jobs
        ui_controller.wait(2)
    
    # Summary
    print("\n" + "="*50)
    print(f"✨ PROCESSING COMPLETE")
    print("="*50)
    print(f"Jobs processed: {jobs_processed}")
    print(f"Jobs matched: {jobs_matched}")
    print(f"Success rate: {(jobs_matched/jobs_processed*100):.1f}%" if jobs_processed > 0 else "N/A")


def main():
    """Main application entry point."""
    parser = argparse.ArgumentParser(
        description="Automated job application system with AI matching"
    )
    parser.add_argument(
        "--scrape-only",
        action="store_true",
        help="Only scrape jobs, don't process applications"
    )
    parser.add_argument(
        "--jobs",
        type=int,
        default=20,
        help="Number of jobs to process (default: 20)"
    )
    parser.add_argument(
        "--skip-setup",
        action="store_true",
        help="Skip AI chat setup (for testing)"
    )
    
    args = parser.parse_args()
    
    # Setup
    print("\n🚀 Automated Job Application System"
    print("────────────────────────────────────")
    
    settings = setup_environment()
    print("✅ Configuration loaded")
    
    # Check if CSV exists
    csv_exists = os.path.exists(settings.CSV_PATH)
    
    # Scrape or load jobs
    if args.scrape_only or not csv_exists:
        df = scrape_jobs(settings)
        if args.scrape_only:
            print("\n✅ Scraping complete. CSV saved.")
            return
    else:
        print(f"\n📂 Loading existing jobs from {settings.CSV_PATH}")
        df = pd.read_csv(settings.CSV_PATH)
        print(f"✅ Loaded {len(df)} jobs")
    
    # Process jobs and send applications
    process_jobs(
        settings,
        df,
        max_jobs=args.jobs,
        skip_chat_setup=args.skip_setup
    )
    
    print("\n✨ Application complete!")


if __name__ == "__main__":
    main()
