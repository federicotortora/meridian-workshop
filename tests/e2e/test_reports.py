"""E2E tests for the Reports view."""
import pytest
from playwright.sync_api import Page, expect


BASE = "http://localhost:3000"


def test_reports_loads(page: Page):
    page.goto(f"{BASE}/reports")
    page.wait_for_load_state("networkidle")
    expect(page.locator("h2")).to_be_visible()


def test_reports_quarterly_table_visible(page: Page):
    page.goto(f"{BASE}/reports")
    page.wait_for_load_state("networkidle")
    tables = page.locator("table")
    assert tables.count() >= 1, "No tables found on Reports page"
    rows = page.locator("tbody tr")
    assert rows.count() > 0, "Quarterly table has no rows"


def test_reports_monthly_chart_visible(page: Page):
    page.goto(f"{BASE}/reports")
    page.wait_for_load_state("networkidle")
    bars = page.locator(".bar")
    assert bars.count() > 0, "Monthly revenue chart has no bars"


def test_reports_mom_table_has_rows(page: Page):
    page.goto(f"{BASE}/reports")
    page.wait_for_load_state("networkidle")
    tables = page.locator("table")
    assert tables.count() >= 2, "Expected at least 2 tables (quarterly + MoM)"


def test_reports_stat_cards_visible(page: Page):
    page.goto(f"{BASE}/reports")
    page.wait_for_load_state("networkidle")
    stat_values = page.locator(".stat-value")
    assert stat_values.count() >= 4, "Expected 4 stat cards"


def test_reports_warehouse_filter(page: Page):
    page.goto(f"{BASE}/reports")
    page.wait_for_load_state("networkidle")

    all_revenue = page.locator(".stat-value").first.inner_text()
    page.select_option("select >> nth=1", label="Tokyo")
    page.wait_for_load_state("networkidle")

    tokyo_revenue = page.locator(".stat-value").first.inner_text()
    assert tokyo_revenue != all_revenue, "Revenue should change when filtering by Tokyo"


def test_reports_no_console_errors(page: Page):
    errors = []
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.goto(f"{BASE}/reports")
    page.wait_for_load_state("networkidle")
    assert errors == [], f"Console errors on reports: {errors}"
