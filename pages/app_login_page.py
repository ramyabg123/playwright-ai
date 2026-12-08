from playwright.sync_api import Page


class AppLoginPage:
    def __init__(self, page: Page, base_url: str) -> None:
        self.page = page
        self.base_url = base_url
        self.username = page.get_by_role("textbox", name="Username", exact=True)
        self.password = page.get_by_role("textbox", name="Password", exact=True)
        self.submit_button = page.get_by_role("button", name="Submit", exact=True)
        self.invalid_username_message = page.locator("#error")
        self.invalid_password_message = page.locator("#error")

    def open(self) -> None:
        if not self.base_url:
            raise RuntimeError("Set the target environment base URL")
        self.page.goto(self.base_url)

    def enter_credentials(self, username: str, password: str) -> None:
        self.username.fill(username)
        self.password.fill(password)

    def sign_in(self) -> None:
        self.submit_button.click()
