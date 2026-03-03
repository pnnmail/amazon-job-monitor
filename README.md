# Amazon Job Monitor

A Python automation tool that continuously monitors Amazon's public job listings page and delivers real-time Telegram notifications when new positions appear within a configurable distance.

---

## What It Does

- Launches a stealth Chrome browser session using `undetected-chromedriver` to avoid bot-detection
- Navigates to the Amazon Hiring portal and searches for jobs near a specified ZIP code
- Parses each job card to extract title, job type, and location
- Filters results by distance (configurable, default: within 50 miles)
- Sends a formatted Telegram message with all matching listings
- Sleeps for a randomised interval and repeats the cycle automatically
- Detects CAPTCHA / human-verification challenges and restarts the session cleanly if triggered

---

## Tech Stack

| Technology | Purpose |
|---|---|
| Python 3.10+ | Core language |
| Selenium | Browser automation and DOM interaction |
| undetected-chromedriver | Stealth Chrome driver (bypasses basic bot-detection) |
| python-telegram-bot | Async Telegram Bot API integration |
| python-dotenv | Secure credential management via `.env` file |

---

## QA & Automation Relevance

This project demonstrates skills that transfer directly to software QA and localization testing workflows:

- **Automated monitoring** — continuous background execution with state-change detection, analogous to regression test suites that watch for unexpected changes in application behaviour
- **DOM parsing & element targeting** — locating UI elements by CSS selector and extracting structured data, the same technique used in UI test automation frameworks (Selenium, Playwright)
- **Bot-detection handling** — recognising and recovering from unexpected application states (CAPTCHA pages), mirroring how QA scripts handle edge cases and error states
- **API integration** — async communication with an external service (Telegram Bot API), similar to test-result reporting pipelines
- **Credential security** — separating secrets from source code via environment variables, a standard practice in professional QA and DevOps environments
- **Configurable parameters** — ZIP code, distance radius, and sleep interval are all environment-controlled, making the tool easy to adapt without touching the code — the same principle behind data-driven testing

---

## Setup

### 1. Clone the repository
```bash
git clone https://github.com/your-username/amazon-job-monitor.git
cd amazon-job-monitor
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure credentials
```bash
cp .env.example .env
```
Open `.env` and fill in your values:
```
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id
ZIP_CODE=99999
MAX_DISTANCE_MILES=50
```

### 4. Run
```bash
python amazon_job_monitor.py
```

---

## Security Note

Credentials are stored in a local `.env` file which is listed in `.gitignore` and never uploaded to the repository. The `.env.example` file shows the required variable names with placeholder values only.

---

## Author

Built as a personal automation project to practice Python scripting, browser automation, and API integration — skills applicable to QA automation and localization testing pipelines.
