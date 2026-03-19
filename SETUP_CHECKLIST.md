# Setup Checklist

Complete this checklist to get the project running. ✅

## Phase 1: Environment Setup

- [ ] **Install Python 3.8+**
  - Download from https://www.python.org
  - Add to PATH during installation

- [ ] **Create Virtual Environment**
  ```bash
  python -m venv venv
  venv\Scripts\activate
  ```

- [ ] **Install Dependencies**
  ```bash
  pip install -r requirements.txt
  ```

## Phase 2: Configuration

- [ ] **Create .env file**
  ```bash
  copy .env.example .env
  ```

- [ ] **Email Service Setup**
  - Go to your email provider's app passwords page
  - Generate app-specific password for your email client
  - Copy password to .env as `EMAIL_PASS`
  - Set `EMAIL_USER` to your email address

- [ ] **Portal Credentials**
  - Open Career Portal in web browser
  - Open Browser DevTools (F12)
  - Go to Network tab
  - Find any request to `/api/jobposts`
  - Copy entire `cookie` header value → `PORTAL_COOKIE` in .env
  - Copy `xsrf-token` header value → `PORTAL_XSRF_TOKEN` in .env

- [ ] **Resume Files**
  - Ensure these 4 PDF files exist in project root:
    - `Resume_Profile_1.pdf`
    - `Resume_Profile_2.pdf`
    - `Resume_Profile_3.pdf`
    - `Resume_Profile_4.pdf`
  - Update file paths in .env if different

- [ ] **CSV Path**
  - Set `CSV_PATH` in .env to location of job postings CSV
  - Or leave as `jobs.csv` if using scraper

## Phase 3: Calibration

- [ ] **Update UI Coordinates (if needed)**
  - Only do this if UI elements are in different positions
  - Run: `python -m tools.find_coordinates`
  - Hover over each UI element and note X, Y coordinates
  - Update coordinates in `src/config/settings.py` if needed

## Phase 4: Execution

- [ ] **First Run - Scrape Only**
  ```bash
  python main.py --scrape-only
  ```
  - Verify this creates `jobs_merged.csv`
  - Check that jobs have been properly parsed

- [ ] **Second Run - Process Jobs (with --skip-setup)**
  ```bash
  python main.py --skip-setup --jobs 3
  ```
  - Verify this doesn't crash
  - Check email sending works
  - Don't run full automation first

- [ ] **Full Run - With Chat Setup**
  ```bash
  python main.py --jobs 20
  ```
  - ⚠️ **DO NOT TOUCH MOUSE** during setup phase
  - First setup takes ~10 seconds
  - Each job takes ~30 seconds
  - Monitor console for success/failure messages

## Phase 5: Verification

- [ ] **Check emails received**
  - Verify at least one email sent successfully
  - Check resume attachment
  - Verify subject line and body format

- [ ] **Review logs**
  - Check console output for ERROR messages
  - Verify job matching worked correctly
  - Note which jobs matched vs rejected

## Phase 6: Optimization

- [ ] **Adjust settings if needed**
  - `JOBS_TO_PROCESS`: Number of jobs per run
  - `AI_THINKING_TIME`: Wait time for AI response (increase if responses truncated)
  - `DPI_SCALE_FACTOR`: Adjust if UI clicks miss (usually 1.0 or 1.5)

- [ ] **Create Git repository** (optional)
  ```bash
  git init
  git add .
  git commit -m "Initial commit: refactored job automation"
  git remote add origin <your-repo-url>
  git push origin main
  ```

## Troubleshooting

### ❌ "Configuration incomplete"
**Solution:** Run through Phase 2 again. All fields in .env.example are required.

### ❌ "SMTP Error: Authentication failed"
**Solution:** Check you're using app-specific password, not main Gmail password.

### ❌ "Authentication failed. Check your cookie and XSRF token"
**Solution:** Tokens expire after 24 hours. Get fresh ones from browser.

### ❌ "UI elements not being clicked"
**Solution:** Run `python -m tools.find_coordinates` to update UI coordinates.

### ❌ "AI response too short"
**Solution:** Increase `AI_THINKING_TIME` in .env (try 35-40 seconds).

### ✅ All tests pass? You're ready to go!

---

## Usage

After setup is complete:

```bash
# Activate virtual environment
venv\Scripts\activate

# Process jobs normaly
python main.py

# Or with options
python main.py --jobs 50 --scrape-only
```

## Support

Refer to:
- **README.md** - User guide and feature overview
- **DEVELOPMENT.md** - Architecture and code structure  
- **REFACTORING_SUMMARY.md** - What changed and why
- **./main.py** - See --help for CLI options

---

**Status:** Ready to setup? Start at Phase 1! ✨
