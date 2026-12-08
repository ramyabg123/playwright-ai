# Test Cases: KAN-2 App Login

**Jira target:** `https://practicetestautomation.com/practice-test-login/`

**Credential handling:** Use the practice credentials published on the target page, supplied as `KAN2_TEST_USERNAME` / `KAN2_TEST_PASSWORD` (or the matching environment-prefixed variables) for automated runs. Do not put credential values in this artifact, source control, logs, screenshots, or Jira comments. Use synthetic values for invalid-input tests.

**Automation note:** The existing Playwright suite was built for the previous login page. Its locators, button name, expected title, and selection/terms controls are stale for this target. Treat all cases below as unvalidated until the suite is retargeted and rerun.

| ID | Scenario | Priority / type | Preconditions | Test data | Steps | Expected result |
|---|---|---|---|---|---|---|
| TC-001 | Login page is accessible | P1 / Acceptance | Browser and network available | Jira target URL | 1. Navigate to the Jira target URL. 2. Wait for the page to load. | The page loads at `https://practicetestautomation.com/practice-test-login/` and displays the “Test login” heading. |
| TC-002 | Username field is present and accepts input | P1 / Acceptance | TC-001 passed | Synthetic username: `test-user` | 1. Locate the textbox labeled Username. 2. Verify it is visible and editable. 3. Fill it with the synthetic value. | The Username textbox is visible, editable, and contains the entered value. |
| TC-003 | Password field is present and accepts input | P1 / Acceptance | TC-001 passed | Synthetic password: `test-password` | 1. Locate the textbox labeled Password. 2. Verify it is visible and editable. 3. Fill it with the synthetic value. | The Password textbox is visible, editable, and accepts the entered value. Verify it uses password input masking. |
| TC-004 | Sign-in button is present | P1 / Acceptance | TC-001 passed | N/A | 1. Locate the Submit button. 2. Verify it is visible and enabled. | The login form exposes a visible, enabled Submit button. |
| TC-005 | User selection is available | P1 / Story/context; blocked pending clarification | Login page open | Any selectable user option, once defined | 1. Inspect the login form for a user-selection control. 2. If present, select an option and verify its selected state. | A user-selection control is available and the selected user is retained. The currently rendered target has no such control, so confirm the requirement or target before marking pass/fail. |
| TC-006 | Terms can be accepted | P1 / Story/context; blocked pending clarification | Login page open | N/A | 1. Inspect the form for a terms acceptance control. 2. If present, accept the terms and verify its state. | A terms control is available and can be accepted. The currently rendered target has no such control, so confirm the requirement or target before marking pass/fail. |
| TC-007 | Valid sign-in grants access | P1 / End-to-end | Login page open; practice credentials are available through environment configuration | Target-page published valid credentials | 1. Enter valid credentials. 2. Click Submit. 3. Verify the resulting page. | The URL contains `/logged-in-successfully/`; success text includes “Congratulations” or “successfully logged in”; a Log out link is visible. |
| TC-008 | Invalid username is rejected | P2 / Negative supplemental | Login page open | Synthetic invalid username; valid practice password | 1. Enter the invalid username and valid password. 2. Click Submit. | The user remains unauthenticated and the page displays “Your username is invalid!”. |
| TC-009 | Invalid password is rejected | P2 / Negative supplemental | Login page open | Valid practice username; synthetic invalid password | 1. Enter the valid username and invalid password. 2. Click Submit. | The user remains unauthenticated and the page displays “Your password is invalid!”. |
| TC-010 | Submit works by keyboard | P2 / Usability supplemental | Login page open | Empty form | 1. Use Tab to move focus to Submit. 2. Press Enter or Space. | Submit is keyboard reachable and activation produces the same validation outcome as clicking it. |
| TC-011 | Login page viewport smoke check | P3 / Responsive exploratory | Login page open | 320x900 and 1920x900 | 1. Load the page at each viewport. 2. Verify username, password, and Submit remain visible. 3. Check for horizontal overflow. | Record visibility and overflow at both widths. These viewport sizes are exploratory; Jira specifies no responsive criterion. |

## Coverage summary

- Total: 11 cases.
- P1: 7 cases; P2: 3 cases; P3: 1 case.
- Explicit Jira acceptance criteria: TC-001 through TC-004.
- Jira story/context additions: TC-005 through TC-007. TC-005 and TC-006 require clarification because the rendered target lacks those controls.
- No case is yet validated against the updated target; retarget the existing suite before using it as coverage evidence.

## Clarifications

- Jira story/context mention user selection and terms acceptance, but these controls are absent from the current target page. Confirm whether the URL, page, or story requirements should change.
- Confirm whether the target page's published success destination and error messages are contractual or supplemental test expectations.
- Confirm supported browsers and responsive breakpoints before treating TC-010 or TC-011 as release gates.
