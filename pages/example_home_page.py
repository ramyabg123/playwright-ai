from playwright.sync_api import Page


class ExampleHomePage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.learn_more_link = page.get_by_role("link", name="Learn more")
        self.documentation_notice = page.get_by_text(
            "This domain is for use in documentation examples without needing permission. "
            "This is not a service; avoid relying on it for testing and monitoring purposes.",
            exact=True,
        )

    def open(self, base_url: str) -> None:
        self.page.goto(base_url)
