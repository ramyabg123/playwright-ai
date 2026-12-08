---
name: playwright-auth-state
description: "Create and reuse authenticated browser state with Playwright for Python, including sync and async APIs and pytest-playwright fixtures. Use when Python browser tests need an authenticated session, reusable login state, or role-specific browser contexts."
---

# Playwright Auth State for Python

## Purpose

Use Playwright Python's `storage_state` to authenticate once and start later browser contexts in that signed-in state. The examples use Python, not the JavaScript/TypeScript Playwright Test runner.

Do not reuse saved state when the login flow itself is under test. Prefer a fresh login for tests whose purpose is to verify authentication.

## Security

- Store state under `playwright/.auth/` and add that directory to `.gitignore`.
- State files can contain cookies and tokens that let someone impersonate the test account. Never commit them, print their contents, attach them to reports, or check them into private repositories.
- Read credentials from environment variables or an approved secret store. Never hard-code credentials in scripts or ask users to paste them into chat.
- Use dedicated, least-privilege test accounts. Keep separate state files for separate roles.
- Treat state as potentially expired or revoked; regenerate it through the approved login flow when authentication fails.

## Create the state file

Create a deliberate setup script, for example `scripts/create_auth_state.py`. Keep it out of the regular test collection so it does not unexpectedly log in during every `pytest` run. The synchronous API example below follows this workspace's `pytest-playwright` conventions:

```python
import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


base_url = os.environ.get("BASE_URL")
username = os.environ.get("TEST_USERNAME")
password = os.environ.get("TEST_PASSWORD")
if not base_url or not username or not password:
    raise RuntimeError("Set BASE_URL, TEST_USERNAME, and TEST_PASSWORD.")

state_path = Path("playwright/.auth/user.json")
state_path.parent.mkdir(parents=True, exist_ok=True)

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()
    page.goto(f"{base_url.rstrip('/')}/login")
    page.get_by_label("Email").fill(username)
    page.get_by_label("Password").fill(password)
    page.get_by_role("button", name="Sign in").click()

    expect(page.get_by_role("button", name="Sign out")).to_be_visible()
    context.storage_state(path=str(state_path))
    browser.close()
```

Replace the URL, locators, and authenticated-state assertion with the application's actual login flow. Verify the signed-in state before saving. For MFA or other interactive steps, complete the organization's approved flow and save state only after confirming authentication.

`storage_state` saves cookies and local storage. If the application stores authentication in IndexedDB, use `context.storage_state(path=str(state_path), indexed_db=True)` when supported by the installed Playwright version. Session storage is not included; only add a narrowly origin-scoped initialization script if the application requires it.

For Playwright's async API, use `async_playwright()` and await the API calls, including `await context.storage_state(path=...)`. Do not mix synchronous and asynchronous APIs in the same setup routine.

## Load state with pytest-playwright

The pytest plugin creates an isolated browser context for each test. To use the saved state for every test in a suite, add or adapt this fixture in `conftest.py`:

```python
from pathlib import Path

import pytest


AUTH_STATE = Path(__file__).parent / "playwright" / ".auth" / "user.json"


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    if not AUTH_STATE.is_file():
        raise pytest.UsageError(
            f"Authentication state not found: {AUTH_STATE}. "
            "Run scripts/create_auth_state.py first."
        )
    return {
        **browser_context_args,
        "storage_state": str(AUTH_STATE),
    }
```

If only certain tests need authentication, do not set it globally. Use the plugin's `browser_context_args` marker on the relevant test module or test, passing `storage_state=str(AUTH_STATE)`. Keep the state file existence check in a fixture or setup check that runs before those tests.

For direct Playwright Python usage outside pytest, pass the state when creating the context:

```python
context = browser.new_context(storage_state="playwright/.auth/user.json")
```

Use one file per role, such as `admin.json` and `user.json`, and apply only the role required by each test. Reusing the same storage file initializes separate contexts; it does not isolate server-side data shared by tests.

## Verify and troubleshoot

1. Confirm the state file exists without opening or logging its contents.
2. Run an authenticated test and assert an observable signed-in signal, such as the expected user menu or protected page content.
3. If the app redirects to login, verify the state belongs to the right environment and role, has not expired, and includes the auth mechanism the app actually uses.
4. Regenerate expired state using the setup script; never make a failing test silently fall back to unauthenticated execution.
5. If tests mutate shared account data, use isolated test accounts or other approved data isolation. Browser-context isolation alone does not isolate backend state.

Follow the official Playwright for Python authentication guidance: https://playwright.dev/python/docs/auth
