# Job Application Automation System

Automated job application system that evaluates job postings using LLM, generates tailored cover emails, and sends applications directly to employers. Integrates with career portal and SMTP email service.

## Features

✨ **Smart Job Matching**
- AI-powered evaluation of job fit based on 4 different resume profiles
- Automatic selection of best-matching resume

🤖 **Automated Email Generation**
- AI-generated, role-tailored cover emails
- Proper formatting with signature sections
- Resume attachment handling

📧 **Reliable Delivery**
- SMTP email service integration with app passwords
- Error handling and retry logic
- Application tracking and logging

🕷️ **Web Scraping**
- Career Portal integration
- Automatic job data consolidation
- HTML cleaning and text normalization

## Project Structure

```
job-application-automation/
├── main.py                    # Entry point
├── requirements.txt           # Python dependencies
├── .env.example              # Configuration template
├── .gitignore                # Git configuration
├── README.md                 # This file
│
└── src/
    ├── config/
    │   ├── settings.py       # Environment & configuration management
    │   └── __init__.py
    │
    ├── scraper/
    │   ├── __init__.py       # JobScraper class
    │   └── [scrapercode]
    │
    ├── automation/
    │   ├── __init__.py       # ChatAutomation class
    │   └── [automationcode]
    │
    ├── email_service/
    │   ├── __init__.py       # EmailSender class
    │   └── [emailcode]
    │
    ├── utils/
    │   ├── text_processor.py  # Text cleaning & formatting
    │   ├── ui_controller.py   # UI automation (win32)
    │   ├── coordinate_finder.py # Find UI element coordinates
    │   └── __init__.py
    │
    └── models/
        ├── __init__.py        # Data models (Job, EmailApplication)
        └── [modelcode]
```

## Installation

### Prerequisites
- Python 3.8+
- Windows OS (uses win32 API for automation)
- Email account with app-specific password enabled
- Career portal access

### Setup Steps

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd job-application-automation
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and fill in all required credentials:
   - Email service credentials (use app-specific password, not main password)
   - Portal session cookie and XSRF token
   - CSV path and resume file names
   - Resume file paths

5. **Prepare resume files**
   - Place your 4 resume PDFs in the project directory
   - Update file paths in `.env`:
     - `RESUME_1_PATH`: Profile 1
     - `RESUME_2_PATH`: Profile 2
     - `RESUME_3_PATH`: Profile 3
     - `RESUME_4_PATH`: Profile 4

6. **Update UI coordinates (if needed)**
   If the chat interface layout changes, find new coordinates:
   ```bash
   python -m tools.find_coordinates
   # Hover over UI elements and note coordinates
   # Update src/config/settings.py UI_COORDS dictionary
   ```

## Usage

### Basic Usage
Process 20 jobs (default):
```bash
python main.py
```

### Scrape Jobs Only
Fetch and save jobs without sending applications:
```bash
python main.py --scrape-only
```

### Process Custom Job Count
```bash
python main.py --jobs 50
```

### Skip AI Chat Setup (for testing)
```bash
python main.py --skip-setup
```

## Configuration

All sensitive credentials are stored in `.env` (local, not committed to Git).

### Required `.env` Settings

```env
# Email Configuration
EMAIL_USER=your_email@example.com
EMAIL_PASS=your_app_specific_password

# Portal Configuration
PORTAL_COOKIE=your_session_cookie
PORTAL_XSRF_TOKEN=your_xsrf_token

# Resume Files
RESUME_1_PATH=Resume_Profile_1.pdf
RESUME_2_PATH=Resume_Profile_2.pdf
RESUME_3_PATH=Resume_Profile_3.pdf
RESUME_4_PATH=Resume_Profile_4.pdf

# Other Settings
CSV_PATH=jobs.csv
JOBS_TO_PROCESS=20
AI_THINKING_TIME=25
```

## How It Works

### 1. Job Scraping
- Authenticates with Career Portal
- Fetches job listings via API
- Cleans HTML and consolidates information
- Saves to CSV

### 2. Job Evaluation
- Displays job description to LLM
- LLM evaluates fit against 4 resume profiles
- Selects best matching resume

### 3. Email Generation
- LLM generates tailored cover email
- Formats with proper spacing and signature
- Validates recipient email

### 4. Application Sending
- Attaches selected resume
- Sends via SMTP email service
- Logs success/failure

## Architecture

### OOP Design Principles

**Modularity**: Each component (scraper, automation, email) is independent
```python
scraper = JobScraper(cookie, token)     # Isolated scraping logic
automation = ChatAutomation(ui, settings)  # Separated LLM interaction
sender = EmailSender(user, pass)        # Dedicated email handling
```

**Configuration Management**: Centralized settings with environment variables
```python
settings = Settings()  # Loads from .env
ui.click(settings.get_scaled_coord("NEW_TAB"))
```

**Data Models**: Type-safe data structures
```python
application = EmailApplication(
    recipient_email="...",
    subject="...",
    body="...",
    resume_choice="1"
)
```

**Text Processing**: Reusable text utilities
```python
processor = TextProcessor()
clean = processor.clean_html(html_text)
formatted = processor.format_email_body([lines])
```

### Error Handling

- Gmail authentication errors logged with helpful messages
- Missing files handled gracefully with warnings
- Invalid configurations caught at startup
- Network errors handled with timeouts

## ⚠️ Important Notes

### Security
- **Never commit `.env`** - It's in `.gitignore` by default
- Use app-specific passwords, not your main password
- Regenerate tokens/passwords if code is compromised

### Automation Safety
- **Don't move mouse during setup** - Chat setup is fully automated
- **Browser must be visible** - UI clicks require visible elements
- **Test with `--skip-setup`** first before full automation

### Portal Configuration
- Cookie/XSRF tokens expire regularly - Regenerate if authentication fails
- Check credentials in `.env.example` for format

## Troubleshooting

### Authentication Errors
```
❌ SMTP Error: Authentication failed
```
**Solution**: Use app-specific password from your email provider, not main password

### Job Scraping Fails
```
❌ Authentication failed. Check your cookie and XSRF token.
```
**Solution**: 
1. Open Career Portal in browser
2. Open DevTools → Network tab
3. Find request to `/api/jobposts`
4. Copy cookie and xsrf-token headers
5. Update `.env`

### UI Coordinates Not Working
```
❌ UI elements not being clicked
```
**Solution**:
1. Update coordinates: `python -m src.utils.coordinate_finder`
2. Hover over each UI element and record position
3. Update `src/config/settings.py` UI_COORDS dictionary

### Missing Resume Files
```
⚠️  Attachment not found: Resume_Profile_1.pdf
```
**Solution**: Verify resume file paths in `.env` and ensure files exist in working directory

## Contributing

Feel free to fork and submit pull requests for improvements:
- Additional resume profiles
- Support for other job boards
- UI coordinate auto-detection
- Database integration for application tracking

## License

MIT License - Feel free to use for personal projects

## Author

Created for automated job application workflow optimization

---

**⚠️ Disclaimer**: Use responsibly. Ensure your applications are genuine and comply with employer policies. Do not spam job applications.
