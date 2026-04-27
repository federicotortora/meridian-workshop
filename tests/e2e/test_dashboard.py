"""E2E tests for the Dashboard view."""
import pytest
from playwright.sync_api import Page, expect


BASE = "http://localhost:3000"


def test_dashboard_loads(page: Page):
    page.goto(BASE)
    expect(page.locator("h2")).to_be_visible()
    expect(page.locator("nav")).to_contain_text("Overview")


def test_dashboard_has_no_console_errors(page: Page):
    errors = []
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.goto(BASE)
    page.wait_for_load_state("networkidle")
    assert errors == [], f"Console errors on dashboard: {errors}"


def test_dashboard_filter_bar_visible(page: Page):
    page.goto(BASE)
    expect(page.locator("select").first).to_be_visible()


def test_dashboard_warehouse_filter(page: Page):
    page.goto(BASE)
    page.wait_for_load_state("networkidle")
    page.select_option("select >> nth=1", label="Tokyo")
    page.wait_for_load_state("networkidle")
    expect(page.locator("main")).to_be_visible()


def test_dashboard_nav_links(page: Page):
    page.goto(BASE)
    nav = page.locator("nav")
    for label in ["Inventory", "Orders", "Finance", "Reports", "Restocking"]:
        expect(nav).to_contain_text(label)
