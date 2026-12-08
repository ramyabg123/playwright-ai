from playwright.sync_api import Page, expect

from pages.example_home_page import ExampleHomePage
from utils.config import AppConfig


def test_tc001_documentation_notice_is_visible(
    page: Page, app_config: AppConfig
) -> None:
    home = ExampleHomePage(page)
    home.open(app_config.base_url)

    expect(home.documentation_notice).to_be_visible()


def test_tc002_learn_more_link_has_expected_destination(
    page: Page, app_config: AppConfig
) -> None:
    home = ExampleHomePage(page)
    home.open(app_config.base_url)

    expect(home.learn_more_link).to_have_attribute(
        "href", "https://iana.org/help/example-domains"
    )


def test_tc003_only_expected_accessible_link_is_present(
    page: Page, app_config: AppConfig
) -> None:
    home = ExampleHomePage(page)
    home.open(app_config.base_url)

    expect(page.get_by_role("link")).to_have_count(1)
    expect(home.learn_more_link).to_be_visible()


def test_tc004_learn_more_link_is_keyboard_reachable(
    page: Page, app_config: AppConfig
) -> None:
    home = ExampleHomePage(page)
    home.open(app_config.base_url)

    page.keyboard.press("Tab")

    expect(home.learn_more_link).to_be_focused()


def test_tc005_page_has_no_horizontal_overflow_at_viewport_boundaries(
    page: Page, app_config: AppConfig
) -> None:
    home = ExampleHomePage(page)
    home.open(app_config.base_url)

    for width in (320, 1920):
        page.set_viewport_size({"width": width, "height": 900})

        expect(home.documentation_notice).to_be_visible()
        expect(home.learn_more_link).to_be_visible()
        has_horizontal_overflow = page.locator("html").evaluate(
            "element => element.scrollWidth > window.innerWidth"
        )

        assert not has_horizontal_overflow, f"Horizontal overflow at {width}px"
