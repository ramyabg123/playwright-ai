import os
from pathlib import Path

import pytest
from playwright.sync_api import Page

from pages.app_login_page import AppLoginPage
from utils.config import AppConfig, load_config


AUTH_DIRECTORY = Path(__file__).parent / "playwright" / ".auth"


def pytest_addoption(parser):
    parser.addoption(
        "--target-env",
        choices=("dev", "qa", "beta", "staging", "prod"),
        default=os.getenv("TARGET_ENV", "dev"),
    )


@pytest.fixture(scope="session")
def app_config(request) -> AppConfig:
    return load_config(request.config.getoption("--target-env"))


@pytest.fixture
def login_page(page: Page, app_config: AppConfig) -> AppLoginPage:
    return AppLoginPage(page, app_config.base_url)


@pytest.fixture(autouse=True)
def configure_page_timeouts(page: Page, app_config: AppConfig) -> None:
    page.set_default_timeout(app_config.action_timeout_ms)
    page.set_default_navigation_timeout(app_config.navigation_timeout_ms)


@pytest.fixture
def authenticated_page(
    browser_type,
    browser_context_args,
    app_config: AppConfig,
):
    auth_state = AUTH_DIRECTORY / f"{app_config.environment}-user.json"
    if not auth_state.is_file():
        raise pytest.UsageError(
            f"Authentication state not found: {auth_state}. "
            f"Run scripts/create_auth_state.py --target-env {app_config.environment} first."
        )

    browser = browser_type.launch()
    context = browser.new_context(
        **browser_context_args,
        storage_state=str(auth_state),
    )
    page = context.new_page()
    page.set_default_timeout(app_config.action_timeout_ms)
    page.set_default_navigation_timeout(app_config.navigation_timeout_ms)

    yield page

    context.close()
    browser.close()
