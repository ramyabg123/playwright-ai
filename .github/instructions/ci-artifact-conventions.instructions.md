---
name: CI Artifact Conventions
description: "Use when editing GitHub Actions workflows or configuring test report, screenshot, video, trace, and build-artifact uploads. Standardizes artifact names, paths, retention, and sensitive-data handling."
applyTo: ".github/workflows/**"
---
# CI Artifact Conventions

- Use artifact names that identify the workflow and execution attempt, for example `playwright-tests-${{ github.run_id }}-${{ github.run_attempt }}`. Include a matrix dimension when separate matrix jobs upload distinct artifacts.
- Keep artifact names deterministic and unique per run/attempt. Do not rely on overwriting an artifact from a previous retry.
- Upload test outputs after the test step with `if: always()` so failed runs retain diagnostics. Upload only paths that the workflow actually produces, such as `test-results/`, `test-reports/`, and an explicitly generated HTML report.
- Set `retention-days: 14` for routine test artifacts. Use a longer period only when a documented release, audit, or incident requirement justifies it and repository policy permits it.
- Keep Playwright traces, screenshots, videos, JUnit/HTML reports, and generated Markdown summaries grouped under named output directories. Do not mix them with source files.
- Never upload `.env` files, credentials, access tokens, private keys, or unredacted personal data. Treat traces and screenshots as potentially sensitive and review artifact paths before uploading.
- Avoid broad upload globs that may capture caches, virtual environments, or unrelated files. Preserve artifacts for failures without deleting prior-run output.
