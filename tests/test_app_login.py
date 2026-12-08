import os
import re

import pytest
from playwright.sync_api import Page, expect

from pages.app_login_page import AppLoginPage
from utils.config import AppConfig


LOGIN_URL = "https://practicetestautomation.com/practice-test-login/"
SUCCESS_URL = re.compile(
    r"https://practicetestautomation\.com/logged-in-successfully/?"
)


def require_test_credentials(app_config: AppConfig) -> tuple[str, str]:
    credential_prefix = (
        "KAN2" if app_config.environment == "dev" else f"{app_config.environment.upper()}_KAN2"
    )
    username = os.getenv(f"{credential_prefix}_TEST_USERNAME") or app_config.test_username
    password = os.getenv(f"{credential_prefix}_TEST_PASSWORD") or app_config.test_password
    if not username or not password:
        pytest.skip(
            f"Set {credential_prefix}_TEST_USERNAME and "
            f"{credential_prefix}_TEST_PASSWORD for the target environment"
        )
    return username, password


def test_tc001_login_page_is_accessible(
    page: Page, login_page: AppLoginPage
) -> None:
    login_page.open()

    expect(page).to_have_url(LOGIN_URL)
    expect(page).to_have_title("Test Login | Practice Test Automation")
    expect(page.get_by_role("heading", name="Test login", exact=True)).to_be_visible()


def test_tc002_username_field_is_visible_and_editable(
    page: Page, login_page: AppLoginPage
) -> None:
    login_page.open()

    expect(login_page.username).to_be_visible()
    expect(login_page.username).to_be_editable()

    login_page.username.fill("test-user")
    expect(login_page.username).to_have_value("test-user")


def test_tc003_password_field_is_visible_masked_and_editable(
    page: Page, login_page: AppLoginPage
) -> None:
    login_page.open()

    expect(login_page.password).to_be_visible()
    expect(login_page.password).to_be_editable()
    expect(login_page.password).to_have_attribute("type", "password")

    login_page.password.fill("test-password")
    expect(login_page.password).to_have_value("test-password")


def test_tc004_submit_button_is_present(
    page: Page, login_page: AppLoginPage
) -> None:
    login_page.open()

    expect(login_page.submit_button).to_be_visible()
    expect(login_page.submit_button).to_be_enabled()


def test_tc007_valid_sign_in_grants_access(
    page: Page, app_config: AppConfig, login_page: AppLoginPage
) -> None:
    username, password = require_test_credentials(app_config)
    login_page.open()
    login_page.enter_credentials(username, password)
    login_page.sign_in()

    expect(page).to_have_url(SUCCESS_URL)
    expect(
        page.get_by_text(re.compile(r"Congratulations|successfully logged in", re.I))
    ).to_be_visible()
    expect(page.get_by_role("link", name="Log out", exact=True)).to_be_visible()


def test_tc008_invalid_username_is_rejected(
    page: Page, app_config: AppConfig, login_page: AppLoginPage
) -> None:
    _, password = require_test_credentials(app_config)
    login_page.open()
    login_page.enter_credentials("incorrectUser", password)
    login_page.sign_in()

    expect(login_page.invalid_username_message).to_have_text("Your username is invalid!")
    expect(page).to_have_url(LOGIN_URL)


def test_tc009_invalid_password_is_rejected(
    page: Page, app_config: AppConfig, login_page: AppLoginPage
) -> None:
    username, _ = require_test_credentials(app_config)
    login_page.open()
    login_page.enter_credentials(username, "incorrectPassword")
    login_page.sign_in()

    expect(login_page.invalid_password_message).to_have_text("Your password is invalid!")
    expect(page).to_have_url(LOGIN_URL)


def test_tc010_submit_is_keyboard_accessible(
    page: Page, app_config: AppConfig, login_page: AppLoginPage
) -> None:
    username, password = require_test_credentials(app_config)
    login_page.open()
    login_page.enter_credentials(username, password)
    login_page.password.press("Tab")

    expect(login_page.submit_button).to_be_focused()
    page.keyboard.press("Enter")

    expect(page).to_have_url(SUCCESS_URL)


def test_tc011_login_controls_fit_mobile_and_desktop_viewports(
    page: Page, login_page: AppLoginPage
) -> None:
    for width in (320, 1920):
        page.set_viewport_size({"width": width, "height": 900})
        login_page.open()

        expect(login_page.username).to_be_visible()
        expect(login_page.password).to_be_visible()
        expect(login_page.submit_button).to_be_visible()

        has_horizontal_overflow = page.locator("html").evaluate(
            "element => element.scrollWidth > window.innerWidth"
        )
        assert not has_horizontal_overflow, f"Horizontal overflow at {width}px"
