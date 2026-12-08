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
5. **Execute:** Tests run only when requested. Production, destructive, data-mutating, or externally consequential tests need fresh, explicit confirmation.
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
