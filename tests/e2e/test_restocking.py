"""E2E tests for the Restocking view."""
import pytest
from playwright.sync_api import Page, expect


BASE = "http://localhost:3000"


def test_restocking_loads(page: Page):
    page.goto(f"{BASE}/restocking")
    page.wait_for_load_state("networkidle")
    expect(page.locator("h2")).to_be_visible()


def test_restocking_budget_input_visible(page: Page):
    page.goto(f"{BASE}/restocking")
    page.wait_for_load_state("networkidle")
    budget_input = page.locator("input[type='number']")
    expect(budget_input).to_be_visible()


def test_restocking_table_has_rows(page: Page):
    page.goto(f"{BASE}/restocking")
    page.wait_for_load_state("networkidle")
    rows = page.locator("tbody tr")
    assert rows.count() > 0, "Restocking table should have items below reorder point"


def test_restocking_stat_cards(page: Page):
    page.goto(f"{BASE}/restocking")
    page.wait_for_load_state("networkidle")
    stat_values = page.locator(".stat-value")
    assert stat_values.count() >= 4, "Expected 4 stat cards"

    items_count = int(stat_values.nth(0).inner_text())
    assert items_count > 0, "Should have items needing restock"


def test_restocking_urgency_badges(page: Page):
    page.goto(f"{BASE}/restocking")
    page.wait_for_load_state("networkidle")
    badges = page.locator(".badge")
    assert badges.count() > 0, "No urgency badges found"


def test_restocking_budget_filters_rows(page: Page):
    page.goto(f"{BASE}/restocking")
    page.wait_for_load_state("networkidle")
    all_rows = page.locator("tbody tr").count()

    budget_input = page.locator("input[type='number']")
    budget_input.fill("1")
    page.wait_for_timeout(300)

    in_budget = page.locator(".row-in-budget").count()
    out_budget = page.locator(".row-out-budget").count()
    assert in_budget + out_budget == all_rows, "All rows should be classified as in/out budget"


def test_restocking_warehouse_filter(page: Page):
    page.goto(f"{BASE}/restocking")
    page.wait_for_load_state("networkidle")

    page.select_option("select >> nth=1", label="Tokyo")
    page.wait_for_load_state("networkidle")
    expect(page.locator("main")).to_be_visible()


def test_restocking_nav_link_active(page: Page):
    page.goto(f"{BASE}/restocking")
    active_link = page.locator("nav a.active, nav .router-link-active")
    expect(active_link).to_contain_text("Restocking")
