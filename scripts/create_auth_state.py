import argparse
from pathlib import Path

from dotenv import load_dotenv
from playwright.sync_api import expect, sync_playwright


from utils.config import load_config


load_dotenv()

parser = argparse.ArgumentParser()
parser.add_argument("--target-env", choices=("dev", "qa", "beta", "staging", "prod"), default="dev")
args = parser.parse_args()

config = load_config(args.target_env)
LOGIN_URL = config.base_url
STATE_PATH = Path("playwright/.auth") / f"{config.environment}-user.json"
username = config.test_username
password = config.test_password

if not username or not password:
    raise RuntimeError(
        f"Set {config.environment.upper()}_TEST_USERNAME and "
        f"{config.environment.upper()}_TEST_PASSWORD in .env"
    )

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()

    page.goto(LOGIN_URL)
    page.get_by_label("Username:", exact=True).fill(username)
    page.get_by_label("Password:", exact=True).fill(password)
    page.get_by_role("checkbox", name="I Agree to the terms and conditions", exact=True).check()
    page.get_by_role("button", name="Sign In", exact=True).click()

    expect(page).not_to_have_url(LOGIN_URL)

    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    context.storage_state(path=str(STATE_PATH))
    browser.close()

print(f"Authentication state saved to {STATE_PATH}")
