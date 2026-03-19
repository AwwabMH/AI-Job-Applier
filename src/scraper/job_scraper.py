"""Job board scraper for university career portal."""

import requests
import pandas as pd
from typing import List, Dict, Any
from bs4 import BeautifulSoup


class JobScraper:
    """
    Scrapes job listings from University Career Portal.
    
    Handles authentication, data cleaning, and consolidation of job
    information into a merged CSV format.
    """
    
    API_BASE_URL = "https://api.example.com/api/jobposts"
    JOBS_PER_PAGE = 20
    
    def __init__(self, cookie: str, xsrf_token: str):
        """
        Initialize scraper with authentication credentials.
        
        Args:
            cookie: Session cookie from browser
            xsrf_token: XSRF protection token
        """
        self.cookie = cookie
        self.xsrf_token = xsrf_token
        self.headers = self._build_headers()
    
    def _build_headers(self) -> Dict[str, str]:
        """
        Build HTTP headers for API requests.
        
        Returns:
            Dictionary of HTTP headers
        """
        return {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "accept": "application/json, text/plain, */*",
            "x-public-xsrf-token": self.xsrf_token,
            "cookie": self.cookie,
            "referer": "https://api.example.com/public/jobposts"
        }
    
    def fetch_jobs(self, total_jobs_needed: int = 120) -> pd.DataFrame:
        """
        Fetch and process job listings from API.
        
        Args:
            total_jobs_needed: Target number of jobs to fetch
            
        Returns:
            DataFrame with processed job listings
        """
        all_jobs = self._fetch_all_pages(total_jobs_needed)
        
        if not all_jobs:
            print("❌ No jobs fetched. Check your credentials.")
            return pd.DataFrame()
        
        df = pd.json_normalize(all_jobs)
        self._clean_dataframe(df)
        self._create_merged_column(df)
        
        return df
    
    def _fetch_all_pages(self, total_needed: int) -> List[Dict[str, Any]]:
        """
        Fetch job data from all necessary pages.
        
        Args:
            total_needed: Total jobs to fetch
            
        Returns:
            List of job dictionaries
        """
        all_jobs = []
        pages_needed = (total_needed // self.JOBS_PER_PAGE) + (
            1 if total_needed % self.JOBS_PER_PAGE > 0 else 0
        )
        
        for page_num in range(pages_needed):
            print(f"📥 Downloading page {page_num + 1}...")
            jobs = self._fetch_page(page_num)
            
            if not jobs:
                print(f"⚠️  No more jobs available. Fetched {len(all_jobs)} total.")
                break
            
            all_jobs.extend(jobs)
        
        return all_jobs
    
    def _fetch_page(self, page_num: int) -> List[Dict]:
        """
        Fetch a single page of job listings.
        
        Args:
            page_num: Page number to fetch (0-indexed)
            
        Returns:
            List of job dictionaries or empty list on error
        """
        url = f"{self.API_BASE_URL}?sort=-publishedAt&page={page_num}&size={self.JOBS_PER_PAGE}"
        
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            return response.json().get('content', [])
        except requests.exceptions.HTTPError as e:
            if response.status_code == 401:
                print("❌ Authentication failed. Check your cookie and XSRF token.")
            else:
                print(f"❌ HTTP Error {response.status_code}: {e}")
            return []
        except Exception as e:
            print(f"❌ Error fetching page: {e}")
            return []
    
    def _clean_dataframe(self, df: pd.DataFrame):
        """
        Clean and normalize dataframe columns.
        
        Converts dates and removes HTML from text fields.
        
        Args:
            df: DataFrame to clean (modified in-place)
        """
        # Clean date columns
        date_cols = ['closingDate', 'publishedAt', 'expectedInterviewDate']
        for col in date_cols:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], unit='ms').dt.strftime('%Y-%m-%d')
        
        # Clean HTML from text columns
        for col in df.columns:
            if df[col].dtype == 'object':
                df[col] = df[col].apply(
                    lambda x: self._clean_html(x) if isinstance(x, str) else x
                )
    
    @staticmethod
    def _clean_html(text: str) -> str:
        """
        Remove HTML tags from text.
        
        Args:
            text: Text possibly containing HTML
            
        Returns:
            Clean text without HTML tags
        """
        if not text or not isinstance(text, str):
            return ""
        
        soup = BeautifulSoup(text, "html.parser")
        clean_text = soup.get_text(separator="\n")
        return "\n".join(
            [line.strip() for line in clean_text.splitlines() if line.strip()]
        )
    
    def _create_merged_column(self, df: pd.DataFrame):
        """
        Create a merged info column combining all relevant job data.
        
        Args:
            df: DataFrame to augment (modified in-place)
        """
        def merge_fields(row: pd.Series) -> str:
            """Combine job fields into formatted text."""
            parts = [
                f"JOB TITLE: {row.get('title', '')}",
                f"COMPANY NAME: {row.get('company.name', '')}",
                f"COMPANY DESCRIPTION:\n{row.get('company.description', '')}",
                f"NATURE OF BUSINESS: {row.get('company.natureOfBusiness', '')}",
                f"COMPANY WEBSITE: {row.get('company.url', '')}",
                f"JOB DESCRIPTION:\n{row.get('jobDescription', '')}",
                f"REQUIREMENTS:\n{row.get('requirements', '')}",
                f"SUBMISSION EMAIL: {row.get('submissionEmail', '')}",
                f"APPLY TO: {row.get('applyToName', '')} ({row.get('applyToJobTitle', '')})"
            ]
            
            # Filter out empty parts
            cleaned_parts = []
            for part in parts:
                if ":\n" in part:
                    content = part.split(":\n")[-1].strip()
                else:
                    content = part.split(": ")[-1].strip()
                
                if content and content != "()":
                    cleaned_parts.append(part)
            
            return "\n\n".join(cleaned_parts)
        
        df['merged_info'] = df.apply(merge_fields, axis=1)
        
        # Move merged_info to first column
        cols = ['merged_info'] + [c for c in df.columns if c != 'merged_info']
        df_reordered = df[cols]
        df.drop(columns=df.columns, inplace=True)
        for col in df_reordered.columns:
            df[col] = df_reordered[col]
    
    def save_to_csv(self, df: pd.DataFrame, filename: str = "jobs_merged.csv"):
        """
        Save processed jobs to CSV file.
        
        Args:
            df: DataFrame to save
            filename: Output filename
        """
        df.to_csv(filename, index=False)
        print(f"✅ Saved {len(df)} jobs to {filename}")
