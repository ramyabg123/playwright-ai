# Test Plan: KAN-2 App Login

## Objective

Verify the login page and sign-in workflow at the URL currently specified by Jira KAN-2. Cover the explicit acceptance criteria first, then track the additional user-selection and terms requirements from the story/context as a discrepancy because the current target page does not expose those controls.

## Scope and basis

**Jira story:** As a user, open the login page, enter a username and password, select a user, accept terms and conditions, and sign in to access the application.

**Acceptance criteria:** The page is accessible at `https://practicetestautomation.com/practice-test-login/` and includes a username field, password field, and sign-in button.

**Context:** Jira also says the page includes user selection and terms and conditions, and that login functionality is already developed.

**Target-page observation:** The rendered page is titled “Test Login | Practice Test Automation” and exposes Username, Password, and Submit. It does not expose a user selector or terms control. Its published positive flow expects a successful-login URL containing `/logged-in-successfully/`, success content, and a Log out link. Its published negative flows show “Your username is invalid!” and “Your password is invalid!” for the respective invalid credential.

**Evidence reviewed:** Current Jira KAN-2, the rendered target page at the Jira URL, and the existing Playwright tests/page object. The current tests were written for a different login page and are not validated against this target.

## Coverage and current automation

| Requirement / scenario | Cases | Priority | Jira scope | Current coverage |
|---|---|---:|---|---|
| Login page accessible at Jira URL | TC-001 | P1 | Acceptance criterion | Existing TC-001 asserts the previous page title; update and rerun |
| Username field present and accepts input | TC-002 | P1 | Acceptance criterion | Existing locator uses the previous page's label; revalidate |
| Password field present and accepts input | TC-003 | P1 | Acceptance criterion | Existing locator uses the previous page's label; revalidate |
| Sign-in/Submit button present | TC-004 | P1 | Acceptance criterion | Existing test expects “Sign In”; target button is “Submit” |
| User can be selected | TC-005 | P1 | Story/context | Target page currently has no user-selection control; blocked by requirement/target mismatch |
| Terms can be accepted | TC-006 | P1 | Story/context | Target page currently has no terms control; blocked by requirement/target mismatch |
| Valid credentials grant access | TC-007 | P1 | Story outcome; behavior documented by target | No valid-login test exists in the current suite |
| Invalid username/password show target errors | TC-008, TC-009 | P2 | Supplemental negative coverage | Existing tests use old-page locators and only assert no URL change; update |
| Keyboard submit and responsive smoke checks | TC-010, TC-011 | P2/P3 | Supplemental | Existing checks use previous-page assumptions; revalidate after retargeting |

## Approach

- **Level:** Browser UI and end-to-end testing with pytest and Playwright.
- **Target configuration:** Set the selected environment's `BASE_URL` to `https://practicetestautomation.com/practice-test-login/` before running the KAN-2 tests.
- **Browser:** Chromium, matching the current `pytest.ini` default. Add other browsers only after confirming the supported-browser matrix.
- **Isolation:** Navigate to the login page fresh for each case; do not rely on saved authentication state.
- **Test data:** Use the public practice credentials documented on the target page for TC-007 and the valid side of negative cases. Configure them as `KAN2_TEST_USERNAME` and `KAN2_TEST_PASSWORD` (or `QA_KAN2_TEST_USERNAME` / `QA_KAN2_TEST_PASSWORD`, etc. for non-dev environments) so old generic demo credentials cannot be mistaken for this target. Do not write credential values into test artifacts or logs. Use synthetic invalid values for negative cases.
- **Assertions:** Prefer accessible labels and roles with Playwright web-first assertions. Assert the observed success URL/content and published negative error text for the current target.
- **Artifacts:** Keep failure screenshots, traces, and videos under existing pytest settings. Do not capture or publish credential values.

## Risks and open questions

- Jira's story/context require user selection and terms acceptance, but neither control appears on the rendered target page. Confirm whether the target URL is correct, the page must be changed, or those story details are no longer required before treating KAN-2 as fully covered.
- Jira's explicit acceptance criteria do not specify success destination or invalid-login copy; those are documented by the target page and are supplemental assertions unless accepted as product requirements.
- The existing page object and tests still contain old-page labels, button names, and role/terms controls. They must be retargeted before their outcomes can be used as evidence for KAN-2.
- Jira does not specify browser support, responsive breakpoints, accessibility conformance level, session lifetime, or logout requirements.

## Entry and exit criteria

**Entry:** `BASE_URL` points to the Jira URL; the public practice account is configured without committing credentials; the target/story mismatch for user selection and terms has an owner or recorded disposition.

**Exit:** TC-001 through TC-004 and TC-007 pass against the Jira target. TC-005 and TC-006 are resolved as passed, removed from scope, or tracked as explicit blockers. Supplemental failures are reported separately from the acceptance criteria.

## Execution order

1. Configure the target URL and update stale page-object locators/button names.
2. Run TC-001 through TC-004 for the explicit Jira acceptance criteria.
3. Confirm the user-selection/terms discrepancy with the product owner; run TC-005 and TC-006 only when the expected controls are settled.
4. Implement and run TC-007 using environment-provided practice credentials.
5. Run the negative, keyboard, and viewport cases (TC-008 through TC-011) as supplemental coverage.
6. Report environment, browser, case ID, outcome, and sanitized evidence; never include credential values.
