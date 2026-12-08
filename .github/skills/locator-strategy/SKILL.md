---
name: locator-strategy
description: "Choose, write, review, or stabilize Playwright locators and selectors in Python tests and page objects. Use for accessible role, label, text, test-id, CSS, duplicate, or flaky locator questions."
argument-hint: "Describe the page element or locator to choose or review."
---

# Playwright Locator Strategy

Use this skill when creating or reviewing selectors for Playwright Python tests, especially page objects. Prefer locators that reflect how a user or assistive technology identifies an element, and make ambiguity or missing evidence explicit.

## Procedure

1. Identify the target element, the user action or assertion, and any relevant page, dialog, form, row, or component scope.
2. Inspect available evidence: requirements, application markup, accessible names, existing tests, or a provided DOM/accessibility snapshot. Do not invent labels, roles, test IDs, or page structure. If the rendered element cannot be determined, ask for a focused snippet or explain what evidence is missing.
3. Choose a locator based on the element's semantics:
   - Interactive elements: `get_by_role()` with the accessible role and name.
   - Form controls: `get_by_label()` when associated with a visible label.
   - Placeholder: use `get_by_placeholder()` only when the placeholder is meaningful and there is no better label.
   - Non-interactive visible content: `get_by_text()` with a suitably exact match.
   - Explicit automation contract: `get_by_test_id()` when user-facing semantics are absent, unstable, or insufficient. Prefer an agreed `data-testid` over styling selectors.
   - CSS: last resort; use a stable, intentional ID or data attribute. Avoid generated classes and DOM-shape selectors.
4. If the locator matches multiple elements, scope it to a meaningful container (for example, a named dialog, form, list item, or table row), then locate the target within that scope. Do not hide ambiguity with `.first`, `.last`, or `.nth()` unless position itself is part of the behavior being tested.
5. Keep the locator close to the test or page-object action it supports. In page objects, use descriptive names and expose user-level actions rather than leaking long selector details into tests.
6. Use Playwright locator assertions and auto-waiting for state. Avoid fixed sleeps and manual polling. Verify uniqueness when diagnosing ambiguity; rely on strict locator behavior rather than choosing an arbitrary match.
7. State the rationale and verification level: verified against a running page, inferred from supplied source/markup, or recommended but unverified. Never claim runtime verification without running against that page.

## Python Examples

```python
from playwright.sync_api import Page, expect


class CheckoutPage:
    def __init__(self, page: Page) -> None:
        self.email_input = page.get_by_label("Email address", exact=True)
        self.place_order_button = page.get_by_role(
            "button", name="Place order", exact=True
        )

    def place_order(self) -> None:
        self.place_order_button.click()


def test_checkout_controls(page: Page) -> None:
    checkout = CheckoutPage(page)
    expect(checkout.email_input).to_be_visible()
    expect(checkout.place_order_button).to_be_enabled()
```

When repeated controls need disambiguation, scope by a stable, meaningful parent:

```python
order_row = page.get_by_role("row").filter(has_text="Order 123")
open_order = order_row.get_by_role("button", name="Open", exact=True)
open_order.click()
```

Use a test ID when the interface has no useful accessible name and the application intentionally exposes a stable testing contract:

```python
page.get_by_test_id("account-menu").click()
```

## Review Checklist

- Does the locator describe the intended element using its role, accessible name, label, or visible text?
- Is the accessible name grounded in the actual page rather than guessed?
- Is the locator unique in its relevant scope?
- If a test ID or CSS selector is used, is there a clear reason a user-facing locator is unsuitable?
- Are positional selectors tied to a behavior whose order is explicitly meaningful?
- Does the test use auto-waiting assertions/actions instead of sleeps?
- Is the verification status stated accurately?

Follow the repository's existing Playwright sync or async API style. These examples use the synchronous API used by this workspace.