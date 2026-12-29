# Project Agent Guidelines

## Tech Stack

- Use Python and the Playwright Python sync API with pytest.
- Reuse pytest fixtures from `conftest.py`; do not create standalone browser setup in test modules.
- Use `pytest-playwright` fixtures such as `page`, `browser_context_args`, and `browser_type`.
- Keep environment-dependent configuration in `utils/config.py` and environment variables.

## Playwright Automation Rules

### Test Structure

- Place browser tests in `tests/` and name test files `test_*.py`.
- Name tests descriptively, preferably with the Jira test-case ID used by the suite.
- Keep tests independent and runnable in isolation, with no shared state or execution-order dependencies.
- Use existing fixtures for the configured environment and page timeouts.
- Pass `--target-env` with `dev`, `qa`, `beta`, `staging`, or `prod` when an environment other than `dev` is required.
- Create a fresh browser context for each test unless reuse is explicitly required and isolated.

### Page Objects

- Put reusable page interactions in `pages/` and expose locators and actions through page-object classes.
- Add type annotations to page-object methods and accept `playwright.sync_api.Page` where appropriate.
- Keep assertions in test functions, not inside page-object methods.
- Do not duplicate locators across tests; centralize stable locators in page objects.
- Keep page objects focused on one page or component.

### Locators

- Prefer user-facing locators: `get_by_role`, `get_by_label`, `get_by_placeholder`, or `get_by_text`.
- Use `exact=True` for role, label, and text locators when the exact name is part of the contract.
- Use stable `data-testid` attributes when semantic locators are not available.
- Avoid brittle XPath, positional locators, and implementation-specific CSS selectors.
- Avoid dynamic nth-child selectors; scope locators to stable containers or landmark roles.
- Re-run or inspect the page snapshot when a locator cannot be justified from user-visible text or accessibility.
- Store locator logic in page objects rather than repeating it in test bodies.

### Assertions and Waiting

- Use Playwright `expect` assertions for visible state, enabled state, values, text, attributes, counts, URLs, and titles.
- Use Playwright auto-waiting and web-first assertions. Never add fixed `time.sleep` calls.
- Prefer exact URLs or compiled URL regexes for navigation assertions.
- Assert meaningful user behavior and application outcomes, not implementation details.
- Close any resources created outside fixture-managed contexts.

### Authentication

- Never hardcode credentials in tests or page objects.
- Read credentials from environment variables or `.env` through `AppConfig`.
- For environment-specific credentials, follow the existing naming pattern:
  - `dev`: `TEST_USERNAME` and `TEST_PASSWORD`
  - other environments: `<ENV>_TEST_USERNAME` and `<ENV>_TEST_PASSWORD`
- Generate reusable authentication state with `python scripts/create_auth_state.py --target-env <env>`.
- Store generated state under `playwright/.auth/<env>-user.json` and do not commit secrets or auth-state files.
- Use the `authenticated_page` fixture for tests that require saved authentication.

### Data and Security

- Keep test data out of source code when it is environment-specific or sensitive.
- Use `.env` for local configuration and keep secret-bearing files untracked.
- Do not log passwords, storage-state contents, tokens, cookies, or other sensitive values.
- Validate environment requirements through clear errors or pytest skips instead of silently falling back.

### Reliability and Performance

- Run one scenario per test unless a viewport loop is an intentional part of the scenario.
- Avoid network mocks unless a test explicitly requires isolated third-party behavior.
- Clean up state created by tests and avoid permanently changing shared application data.
- Set viewport changes through `page.set_viewport_size` and test desktop and mobile behavior explicitly.
- Use existing action and navigation timeouts from `conftest.py` and `AppConfig`.
- Do not use broad exception handlers to hide Playwright failures.

### Artifacts

- Preserve the pytest configuration in `pytest.ini` for Chromium, tracing, screenshots, and video behavior.
- Run Playwright tests with `pytest -v` or a narrow node ID first; use `pytest -n auto` only when test isolation is confirmed.
- Treat failure traces, screenshots, videos, HTML reports, and XML reports as generated artifacts.
- Keep reports under the existing `test reports/` and `test-results/` areas rather than adding ad hoc report locations.
- Add useful assertions and failure context, but do not print credentials or sensitive state.

## Verification

Before finishing a browser-test change:

1. Run the smallest relevant pytest selection that covers the change.
2. Run the complete affected test file when the change could affect multiple scenarios.
3. Inspect failure artifacts before retrying or changing locators.
4. Confirm tests pass in isolation and, when stateful, with the configured target environment.

## Commands

```powershell
python -m pip install -r requirements.txt
python -m playwright install chromium
pytest -v
pytest -v tests/test_app_login.py
pytest -v tests/test_app_login.py::test_tc007_valid_sign_in_grants_access --target-env dev
python scripts/create_auth_state.py --target-env dev
```
