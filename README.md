# playwright-ai

Python pytest and Playwright project for automating web login tests with reusable page objects, environment-based configuration, AI agents, and MCP servers.

This project uses the synchronous Playwright API and `pytest-playwright` fixtures. The example smoke test targets `https://example.com`; the KAN-2 login tests target the Practice Test Automation login page.

## Setup

Requires Python 3.12 or newer. In PowerShell:

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m playwright install chromium
```

In macOS/Linux, use `python3 -m venv .venv` and `source .venv/bin/activate` instead. For Linux CI, install browsers with `python -m playwright install --with-deps chromium`.

## Run

```powershell
pytest
pytest --headed
pytest --browser firefox
pytest -n auto
pytest --html=report.html --self-contained-html
```

Install another browser before selecting it, for example `python -m playwright install firefox`. The default pytest options use Chromium headlessly and retain traces/videos on failure plus failure screenshots in `test-results/`. Open a trace with `python -m playwright show-trace path/to/trace.zip`.

## MCP servers

This workspace includes Playwright and Atlassian MCP servers in `.vscode/mcp.json`.

- The Playwright server runs `@playwright/mcp` through `npx`.
- The Atlassian server uses Atlassian's official remote endpoint and reads its `Authorization` header from the local `ATLASSIAN_AUTHORIZATION` environment variable. It can access Jira, Confluence, and other Atlassian products permitted to the token.

For a personal Atlassian API token, set `ATLASSIAN_AUTHORIZATION` to `Basic ` followed by the Base64 encoding of `your-email:your-api-token`. Keep the value out of workspace files and source control. Close VS Code completely, then run this in PowerShell to enter your credentials without putting them in chat or a saved command:

```powershell
$credential = Read-Host "Enter email:API-token" -AsSecureString
$ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($credential)
try {
    $plain = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($ptr)
    $encoded = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($plain))
    $env:ATLASSIAN_AUTHORIZATION = "Basic $encoded"
} finally {
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($ptr)
    Remove-Variable plain, credential
}
code .
```

Enter your Atlassian account email, a colon, and your API token at the prompt. `code .` reopens the workspace with the variable available to MCP. Atlassian must allow API-token authentication for your organization; otherwise use OAuth.

After VS Code reloads the workspace configuration:

1. Open the Command Palette.
2. Run `MCP: List Servers`.
3. Select `atlassian` and start it.
4. Confirm the Atlassian connection is available.

Review MCP actions before approving writes or changes to Jira issues and Atlassian pages.

## Environments

Configure `.env` with environment-specific URLs and credentials.

```dotenv
TARGET_ENV=dev
BASE_URL=https://dev.example.com
TEST_USERNAME=
TEST_PASSWORD=

QA_BASE_URL=https://qa.example.com
QA_TEST_USERNAME=
QA_TEST_PASSWORD=

BETA_BASE_URL=https://beta.example.com
BETA_TEST_USERNAME=
BETA_TEST_PASSWORD=

ACTION_TIMEOUT_MS=10000
NAVIGATION_TIMEOUT_MS=30000
```

Select an environment on the command line:

```powershell
pytest --target-env dev
pytest --target-env qa
pytest --target-env beta
```

Do not commit `.env`. Use CI secret variables for credentials and keep production tests read-only unless explicitly approved.

## Layout

- `tests/`: behavior-focused pytest scenarios.
- `pages/`: page objects with stable locators and user-level actions.
- `test-artifacts/plans/` and `test-artifacts/cases/`: timestamped test plans and generated test-case documents saved by the AI Agent Factory.
- `agent-runs/`: timestamped orchestration logs (ignored by Git).
- `conftest.py`: pytest options and shared fixtures; plugin fixtures manage browser, context, and page lifecycle per test.
- `utils/config.py`: environment URL and timeout settings.
- `test_data/`: reserved for non-secret test data.
- `.github/workflows/tests.yml`: install dependencies/browsers and run tests on pushes and pull requests.

Prefer role, label, and `data-testid` locators. Use Playwright assertions instead of fixed sleeps, and keep tests independent for reliable parallel runs.
