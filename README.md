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

## Agent and Playwright Automation Rules

The complete project-wide agent instructions are maintained in [AGENTS.md](AGENTS.md). Keep automation changes aligned with these rules:

### Test Structure

- Use Python, the Playwright Python sync API, pytest, and `pytest-playwright`.
- Reuse fixtures from `conftest.py`; do not create standalone browser setup in test modules.
- Place browser tests in `tests/` as `test_*.py` files.
- Use descriptive names and Jira test-case IDs when available.
- Keep tests independent and runnable in isolation, with no shared state or execution-order dependencies.
- Use `--target-env dev|qa|beta|staging|prod` for non-default environments.
- Create a fresh browser context per test unless reuse is explicitly required and isolated.

### Page Objects and Locators

- Reuse and extend page-object classes under `pages/`.
- Type-annotate page-object methods and accept `playwright.sync_api.Page` where appropriate.
- Keep assertions in tests, not in page-object methods.
- Prefer `get_by_role`, `get_by_label`, `get_by_placeholder`, and `get_by_text`.
- Use `exact=True` for role, label, and text locators when exact matching is contractually relevant.
- Use stable `data-testid` attributes only when semantic locators are unavailable.
- Avoid XPath, positional selectors, dynamic nth-child selectors, and implementation-specific CSS selectors.
- Centralize locator logic in page objects instead of repeating it in test bodies.

### Assertions and Waiting

- Use Playwright `expect` assertions for visible state, enabled state, values, text, attributes, counts, URLs, and titles.
- Rely on Playwright auto-waiting and web-first assertions.
- Never use fixed `time.sleep` waits.
- Prefer exact URLs or compiled URL regexes for navigation assertions.
- Assert meaningful user behavior and application outcomes rather than implementation details.
- Close resources created outside fixture-managed contexts.

### Authentication and Secrets

- Never hardcode credentials in tests or page objects.
- Read credentials through `.env` and `AppConfig`.
- For `dev`, use `TEST_USERNAME` and `TEST_PASSWORD`. For other environments, use `<ENV>_TEST_USERNAME` and `<ENV>_TEST_PASSWORD`.
- Generate state with `python scripts/create_auth_state.py --target-env <env>`.
- Store authentication state under `playwright/.auth/<env>-user.json`; do not commit secrets or state files.
- Use the `authenticated_page` fixture for tests that require saved authentication.
- Never log passwords, storage-state contents, tokens, cookies, or other sensitive values.

### Reliability and Artifacts

- Run one scenario per test unless a viewport loop is intentionally part of the scenario.
- Clean up state created by tests and avoid permanently changing shared application data.
- Test desktop and mobile viewports through `page.set_viewport_size`.
- Use existing action and navigation timeouts from `conftest.py` and `AppConfig`.
- Preserve the Chromium, tracing, video, and screenshot options in `pytest.ini`.
- Run a narrow pytest selection first, then the affected test file.
- Use `pytest -n auto` only after test isolation is confirmed.
- Keep generated reports and evidence in `test-reports/` and `test-results/`.
- Inspect failure traces, screenshots, and videos before changing locators or retrying.

## Automation Commands

```powershell
python -m pip install -r requirements.txt
python -m playwright install chromium
pytest -v
pytest -v tests/test_app_login.py
pytest -v tests/test_app_login.py::test_tc007_valid_sign_in_grants_access --target-env dev
python scripts/create_auth_state.py --target-env dev
```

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

## AI Agents and Orchestration

The workspace provides a user-invocable **AI Agent Factory** for coordinating the QA workflow. In GitHub Copilot Chat, select **AI Agent Factory** and provide a Jira issue key or user story plus the stages you want to run. The factory uses the authorized Jira integration when available, clarifies ambiguous requirements, coordinates specialists, validates their outputs, and records each run. Specialists work only within their assigned scope.

### Agent roles

- [AI Agent Factory](.github/agents/ai-agent-factory.agent.md): owns intake, clarification, stage sequencing, approvals, scope control, and run logs.
- [Test Planner Agent](.github/agents/test-planner.agent.md): maps requirements to risks, scenarios, test levels, and coverage gaps.
- [Test Case Generator](.github/agents/test-case-generator.agent.md): creates traceable positive, negative, edge, and boundary cases from an approved plan.
- [Automation Code Generator Agent](.github/agents/automation-code-generator.agent.md): implements approved cases as pytest and Playwright tests using the repository's page objects and fixtures.
- [Test Execution Agent](.github/agents/test-execution.agent.md): runs the requested pytest target and reports outcomes and artifacts; retries are opt-in.
- [Failure Analysis Agent](.github/agents/failure-analysis.agent.md): classifies existing failures from output and artifacts; it does not rerun tests or edit code.
- [Locator Self-Healing Agent](.github/agents/locator-self-healing.agent.md): diagnoses locator failures and evaluates candidate selectors; permanent changes require separate approval.
- [Test Reporting Agent](.github/agents/test-reporting.agent.md): summarizes available execution results, coverage evidence, failures, retries, and artifacts.
- [Test Maintenance Agent](.github/agents/test-maintenance.agent.md): reviews automation for stale, duplicated, brittle, or costly tests and recommends focused maintenance.

### Workflow and approvals

The factory uses a staged workflow and pauses at approval gates:

1. **Intake and clarify:** Read the Jira story and relevant project evidence. The [grill-me skill](.github/skills/grill-me/SKILL.md) guides a one-question-at-a-time clarification interview and decision log.
2. **Plan:** The Test Planner maps each acceptance criterion to scenarios or explicitly records a gap. The plan is saved under `test-artifacts/plans/` before plan approval is requested.
3. **Design cases:** After plan approval, the Test Case Generator creates traceable cases under `test-artifacts/cases/`. The factory waits for case approval before automation.
4. **Automate:** After case approval, the user approves an exact file allowlist. The default is `tests/**` and `pages/**`; changes to configuration, fixtures, dependencies, or workflows need separate path-level approval.
5. **Execute:** Tests run only when requested, except that approving automation also approves one focused, safe run of the new tests on a non-production target. Production, destructive, data-mutating, or externally consequential tests need fresh, explicit confirmation.
6. **Analyze and report:** Failures are preserved for diagnosis. Failure analysis is read-only; locator changes need separate approval. The reporting agent summarizes available run evidence after execution.

Each orchestration run creates a timestamped Markdown record in `agent-runs/`. Plans and cases retain their issue key and UTC timestamp in their filenames. The factory records approvals, allowed paths, invoked agents, validation results, artifacts, and unresolved risks; it must not treat one stage's approval as approval for the next.

### Skills and instructions

Skills provide task-specific guidance and are used when relevant:

- [Grill Me](.github/skills/grill-me/SKILL.md): structured clarification and decision interviews.
- [Locator Strategy](.github/skills/locator-strategy/SKILL.md): choosing and validating accessible, stable Playwright locators.
- [Playwright Auth State](.github/skills/playwright-auth-state/SKILL.md): creating and reusing authenticated browser state while protecting cookies and tokens.

The [CI Artifact Conventions instruction](.github/instructions/ci-artifact-conventions.instructions.md) applies to `.github/workflows/**`. It standardizes artifact naming, retention, output paths, and sensitive-data handling for test reports, screenshots, traces, videos, and build outputs.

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
