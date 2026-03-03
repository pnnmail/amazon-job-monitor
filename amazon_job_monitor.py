import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
import time
import random
import asyncio
import telegram
import re
import subprocess
import os
from dotenv import load_dotenv

# Load credentials from .env file (never hardcode tokens in source code)
load_dotenv()
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
ZIP_CODE = os.getenv("ZIP_CODE", "00000")          # Your local ZIP code
MAX_DISTANCE_MILES = float(os.getenv("MAX_DISTANCE_MILES", "50"))

bot = telegram.Bot(TOKEN)


# ---------------------------------------------------------------------------
# Telegram notification helpers
# ---------------------------------------------------------------------------

async def send_message(text: str, chat_id: str) -> None:
    """Send a Telegram message to the specified chat."""
    async with bot:
        await bot.send_message(text=text, chat_id=chat_id)


# ---------------------------------------------------------------------------
# Chrome driver setup
# ---------------------------------------------------------------------------

def get_chrome_version() -> int:
    """
    Read the locally installed Chrome version from the Windows registry.
    Returns the major version number as an integer (e.g. 124).
    """
    result = subprocess.check_output(
        r'reg query "HKEY_CURRENT_USER\Software\Google\Chrome\BLBeacon" /v version',
        shell=True
    )
    version = re.search(r'(\d+)\.', result.decode()).group(1)
    return int(version)


def start_driver() -> uc.Chrome:
    """
    Launch an undetected Chrome instance configured to minimize bot-detection
    fingerprints (disabled automation flags, geolocation blocked, etc.).
    """
    version = get_chrome_version()

    options = uc.ChromeOptions()
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1280,800")
    options.add_argument("--start-maximized")

    # Block geolocation prompts so they don't interrupt the session
    prefs = {"profile.default_content_setting_values.geolocation": 2}
    options.add_experimental_option("prefs", prefs)

    options.headless = False  # Headless mode is more easily detected; keep visible

    driver = uc.Chrome(
        options=options,
        version_main=version,
        use_subprocess=True
    )
    return driver


# ---------------------------------------------------------------------------
# Bot-detection check
# ---------------------------------------------------------------------------

def is_bot_check_present(driver: uc.Chrome) -> bool:
    """
    Detect whether Amazon has served a CAPTCHA / human-verification page.
    Returns True if the challenge is present, False otherwise.
    """
    try:
        driver.find_element(
            By.XPATH,
            "//h1[contains(text(), \"Let's confirm you are human\")]"
        )
        return True
    except NoSuchElementException:
        return False


# ---------------------------------------------------------------------------
# Job scraping logic
# ---------------------------------------------------------------------------

def scrape_jobs(driver: uc.Chrome) -> str:
    """
    Search Amazon Hiring for jobs near the configured ZIP code and return
    a formatted string of listings within MAX_DISTANCE_MILES.
    Returns an empty string if no matching jobs are found.
    """
    # Enter ZIP code in the search bar and trigger search
    zipcode_input = driver.find_element(By.ID, "zipcode-nav-search")
    zipcode_input.clear()
    zipcode_input.send_keys(ZIP_CODE)
    zipcode_input.send_keys(Keys.RETURN)
    time.sleep(5)

    print("Scraping job listings...")
    job_cards = driver.find_elements(By.CSS_SELECTOR, "[data-test-id='JobCard']")
    results = ""

    for job in job_cards:
        try:
            title    = job.find_element(By.CSS_SELECTOR, ".jobDetailText strong").text
            job_type = job.find_elements(By.CSS_SELECTOR, ".jobDetailText")[1].text
            location = job.find_element(By.CSS_SELECTOR, ".hvh-careers-emotion-1i5392n").text

            # Filter by distance: only include jobs within the configured radius
            if "Within" in location and "mi" in location:
                miles = float(location.split("Within")[1].split("mi")[0].strip())
                if miles < MAX_DISTANCE_MILES:
                    results += f"Title: {title}\n{job_type}\nLocation: {location}\n\n"

        except Exception as e:
            print(f"Warning: could not parse one job card — {e}")

    return results


# ---------------------------------------------------------------------------
# Main monitoring loop
# ---------------------------------------------------------------------------

def main() -> None:
    """
    Continuously monitor Amazon Hiring for new job listings.
    On each cycle:
      1. Launch a stealth Chrome session.
      2. Check for bot-detection challenges; restart if caught.
      3. Scrape nearby job cards and send matches via Telegram.
      4. Quit the browser and sleep a randomised interval before repeating.
    """
    while True:
        driver = start_driver()
        driver.get("https://hiring.amazon.com/app#/jobSearch")
        time.sleep(7)

        # Dismiss any modal/overlay that may have appeared on load
        ActionChains(driver).send_keys(Keys.ESCAPE).perform()
        time.sleep(5)

        # If Amazon served a CAPTCHA, restart the session cleanly
        if is_bot_check_present(driver):
            print("Bot-check page detected — restarting session...")
            driver.quit()
            time.sleep(3)
            continue

        try:
            job_text = scrape_jobs(driver)

            if job_text.strip():
                message = f"Job Update:\n\n{job_text}"
                asyncio.run(send_message(message, CHAT_ID))
                print("Notification sent.")
            else:
                print("No matching jobs found this cycle.")

        except Exception as e:
            error_msg = f"Scraper error: {e}"
            print(f"Error: {error_msg}")
            asyncio.run(send_message(f"Scraper failed: {error_msg}", CHAT_ID))

        finally:
            driver.quit()

        # Randomise sleep interval to reduce detection likelihood
        sleep_time = random.randint(40, 70)
        print(f"Sleeping {sleep_time}s before next cycle...\n")
        time.sleep(sleep_time)


if __name__ == "__main__":
    main()
