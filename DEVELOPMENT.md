# Development Guide

This document provides technical details about the architecture and design of the Job Application Automation system.

## Architecture Overview

The project follows a modular, layered architecture with clear separation of concerns:

```
┌─────────────────────────────────────────┐
│      main.py (Entry Point)              │
│      CLI & workflow orchestration       │
└─────────────────┬───────────────────────┘
                  │
      ┌───────────┴───────────┐
      │                       │
┌─────▼──────┐         ┌─────▼──────┐
│  Scraper   │         │ Automation │
│  Layer     │         │ Layer      │
│            │         │            │
│ JobScraper │         │ ChatAuto-  │
│            │         │ mation     │
│ • API fetch│         │ • UI click │
│ • Parse    │         │ • AI prompt│
│ • Clean    │         │ • Response │
│ • Save CSV │         │   parse    │
└────────────┘         └──────┬─────┘
                               │
                    ┌──────────┴──────────┐
                    │                     │
              ┌─────▼──────┐       ┌─────▼──────┐
              │   Email    │       │   Utils    │
              │   Layer    │       │   Layer    │
              │            │       │            │
              │EmailSender │       │UIController│
              │            │       │TextProcess │
              │ • Auth     │       │  -or       │
              │ • Send     │       │CoordinateFinder
              │ • Attach   │       │            │
              └────────────┘       └────────────┘
                    ▲
                    │
        ┌───────────┴──────────┐
        │                      │
   ┌────▼─────┐         ┌─────▼────┐
   │ Config   │         │  Models  │
   │ Layer    │         │  Layer   │
   │          │         │          │
   │Settings  │         │Job       │
   │ • Load   │         │EmailApp  │
   │   .env   │         │ • Validate
   │ • Coords │         │ • Serialize
   │ • Validate│        │          │
   └──────────┘         └──────────┘
```

## Module Structure

### `config/` - Configuration Management
**Responsible for:** Loading and managing application settings from environment files

- **settings.py**: Central settings class
  - Loads all variables from `.env` file
  - Provides UI coordinate access with DPI scaling
  - Validates required credentials at startup
  - Manages resume file mappings

**Design Pattern:** Singleton-like (instantiated once at startup)

```python
settings = Settings()  # Loads from .env
coords = settings.get_scaled_coord("NEW_TAB")  # DPI-scaled coordinates
```

### `models/` - Data Structures
**Responsible for:** Defining typed data classes for domain objects

- **job_model.py**: Data models
  - `Job`: Represents a job posting with all details
  - `EmailApplication`: Represents an application to send

**Design Pattern:** Data Classes with validation methods

```python
@dataclass
class EmailApplication:
    recipient_email: str
    subject: str
    body: str
    resume_choice: str
    is_match: bool = True
    
    def validate(self) -> bool:
        # Custom validation logic
```

### `scraper/` - Web Scraping
**Responsible for:** Fetching job data from external APIs

- **job_scraper.py**: JobScraper class
  - Authenticates with Career Portal API
  - Handles pagination
  - Cleans HTML content
  - Creates merged job information column
  - Saves to CSV

**Design Pattern:** Single Responsibility (scraping only)

```python
scraper = JobScraper(cookie, xsrf_token)
df = scraper.fetch_jobs(120)  # Returns DataFrame
scraper.save_to_csv(df)
```

### `automation/` - UI Automation
**Responsible for:** Interacting with LLM chat interface

- **chat_automation.py**: ChatAutomation class
  - Sets up initial chat environment
  - Submits job descriptions to LLM
  - Parses LLM responses
  - Creates EmailApplication objects

**Design Pattern:** Orchestrator (coordinates multiple services)

```python
chat = ChatAutomation(ui_controller, settings)
chat.setup_chat()  # Setup phase
app = chat.process_job_description(job_text)  # Per-job phase
```

### `email_service/` - Email Handling
**Responsible for:** Sending formatted emails with attachments

- **email_sender.py**: EmailSender class
  - Creates MIME messages
  - Handles file attachments
  - Connects to SMTP server
  - Error handling for auth failures

**Design Pattern:** Service (single responsibility for email)

```python
sender = EmailSender(user, password)
sender.send_email(
    to_email="...",
    subject="...",
    body="...",
    attachment_filename="Resume.pdf"
)
```

### `utils/` - Utilities
**Responsible for:** Low-level helper functions

- **text_processor.py**: TextProcessor class
  - Cleans HTML content
  - Formats email bodies
  - Extracts data from text (regex)
  - Separates signatures from content

- **ui_controller.py**: UIController class
  - Abstracts win32 API calls
  - Provides keyboard input methods
  - Handles mouse movement and clicks
  - Manages screen coordinates with DPI scaling

- **coordinate_finder.py**: CoordinateFinder class
  - Tracks mouse position
  - Helps identify UI element coordinates

**Design Pattern:** Utilities (stateless, reusable functions)

```python
processor = TextProcessor()
clean = processor.clean_html(html)
formatted = processor.format_email_body(lines)

ui = UIController(settings)
ui.click("NEW_TAB")
ui.type_text("hello")
ui.hotkey('ctrl', 's')
```

## Data Flow

### Scraping Flow
```
1. Settings loads credentials from .env
2. JobScraper authenticates with Career Portal API
3. Fetches job listings page by page
4. Cleans HTML from each job field
5. Merges fields into consolidated "merged_info" column
6. Saves to CSV file
7. Returns pandas DataFrame
```

### Job Application Flow
```
1. Load CSV or scrape fresh jobs
2. For each job:
   a. ChatAutomation.setup_chat() [first job only]
      - Open browser tab
      - Select LLM model
      - Upload resume files
   b. ChatAutomation.process_job_description()
      - Build evaluation prompt with job description
      - Submit to LLM via UI automation
      - Wait for LLM response (25 seconds)
      - Copy response from chat
      - Parse into EmailApplication object
   c. If is_match=True:
      - Get resume file path from resume_choice
      - EmailSender.send_email() with attachment via SMTP
      - Log success/failure
   d. Wait 2 seconds before next job
3. Print summary statistics
```

### Configuration Flow
```
1. Application starts
2. Settings.__init__()
   - Loads .env file
   - Validates all required fields present
   - Error if any required field missing
3. UI coordinates loaded
   - Base coordinates × DPI_SCALE_FACTOR
   - Cached for performance
4. Credentials ready for components
```

## OOP Principles Applied

### 1. **Single Responsibility Principle**
- Each class has one reason to change
- JobScraper: Only scraping logic
- EmailSender: Only email logic
- TextProcessor: Only text transformation

### 2. **Open/Closed Principle**
- Open for extension (can add new functionality)
- Closed for modification (existing components unchanged)
- Example: Can add new resume types by updating .env

### 3. **Dependency Injection**
- Components receive dependencies in constructor
- ChatAutomation depends on UIController and Settings
- Easier to test and mock

```python
# Instead of: chat = ChatAutomation()  # Creates own dependencies
# We do:
chat = ChatAutomation(ui_controller, settings)  # Receives dependencies
```

### 4. **Composition Over Inheritance**
- ChatAutomation uses TextProcessor and UIController (composition)
- No deep inheritance hierarchies
- More flexible than inheritance

### 5. **Encapsulation**
- Private methods prefixed with `_`
- Public API clearly documented
- Internal implementation details hidden

```python
class ChatAutomation:
    def process_job_description(self):  # Public API
        response = self._retrieve_ai_response()  # Private implementation
        return self._parse_ai_response(response)  # Private implementation
```

## Error Handling

### Authentication Errors
```python
# Email credentials wrong
❌ SMTP Error: Authentication failed. Check your credentials.
→ Solution: Use app-specific password

# Portal credentials expired
❌ Authentication failed. Check your cookie and XSRF token.
→ Solution: Regenerate from browser
```

### Validation at Entry Points
```python
if not settings.validate():
    print("⚠️  Missing required setting")
    sys.exit(1)
```

### Graceful Degradation
```python
# Missing resume file → Warning, continue with next job
if not os.path.exists(attachment_path):
    print(f"⚠️  Attachment not found")
    # Continue without attachment
```

## Extending the Codebase

### Adding a New Resume Type
1. Update .env with new resume path:
   ```
   RESUME_5_PATH=Resume_Data_Science.pdf
   ```

2. Update settings.py RESUME_FILES:
   ```python
   self.RESUME_FILES = {
       ...,
       "5": os.getenv("RESUME_5_PATH", "...")
   }
   ```

3. AI prompt automatically adapts (in ChatAutomation._build_evaluation_prompt)

### Adding Support for New Portal
1. Create new scraper class:
   ```python
   class NewPortalScraper:
       def __init__(self, credentials):
           ...
       def fetch_jobs(self):
           # Implement scraping
   ```

2. Update main.py to add command-line option:
   ```python
   parser.add_argument("--source", choices=["portal1", "portal2"])
   ```

3. Conditional scraper instantiation based on source

### Adding Email Template System
1. Create templates/ directory
2. Add template.html
3. Update EmailSender to render templates:
   ```python
   body = render_template("email.html", context={...})
   ```

## Testing Considerations

### Unit Tests
```python
# Test TextProcessor independently
def test_clean_html():
    processor = TextProcessor()
    result = processor.clean_html("<p>Hello</p>")
    assert result == "Hello"
```

### Integration Tests
```python
# Test ChatAutomation with mock UI
ui_mock = MagicMock()
chat = ChatAutomation(ui_mock, settings)
```

### E2E Tests
```python
# Test entire flow with real job data
if __name__ == "__main__":
    main()
```

## Performance Notes

- **DPI Scaling Cached**: UI coordinates pre-calculated at startup
- **CSV Loading**: Large CSVs loaded once into DataFrame
- **AI Wait Time**: 25 seconds between submissions (configurable)
- **Job Batch Processing**: Sequential, one job at a time (to avoid API rate limits)

## Dependencies

- **pandas**: Data manipulation (scraping, CSV handling)
- **requests**: HTTP requests (API calls)
- **beautifulsoup4**: HTML parsing (data cleaning)
- **pyautogui**: Keyboard/mouse automation
- **pyperclip**: Clipboard operations
- **python-dotenv**: Environment variable loading
- **pywin32**: Windows API (mouse clicks, DPI awareness)
- **smtplib**: SMTP email protocol (built-in)

## Security Considerations

1. **Secrets Management**
   - All credentials in .env (not committed)
   - .gitignore prevents accidental exposure
   - Never hardcode credentials

2. **Email Security**
   - Use app-specific passwords (not main password)
   - SMTP_SSL for encrypted connection
   - Error messages don't reveal full credentials

3. **Input Validation**
   - Email addresses validated with regex
   - Resume files validated before attachment
   - Settings validated at startup

4. **Rate Limiting**
   - 2-second delay between jobs
   - Prevents API rate limiting
   - Prevents spam detection

---

**For Questions:** Refer to README.md for usage or create detailed GitHub issues for bugs.
