"""E2E tests for the Inventory view."""
import pytest
from playwright.sync_api import Page, expect


BASE = "http://localhost:3000"


def test_inventory_loads(page: Page):
    page.goto(f"{BASE}/inventory")
    page.wait_for_load_state("networkidle")
    expect(page.locator("h2")).to_be_visible()
    expect(page.locator("table")).to_be_visible()


def test_inventory_table_has_rows(page: Page):
    page.goto(f"{BASE}/inventory")
    page.wait_for_load_state("networkidle")
    rows = page.locator("tbody tr")
    assert rows.count() > 0, "Inventory table has no rows"


def test_inventory_warehouse_filter(page: Page):
    page.goto(f"{BASE}/inventory")
    page.wait_for_load_state("networkidle")
    all_count = page.locator("tbody tr").count()

    page.select_option("select >> nth=1", label="Tokyo")
    page.wait_for_load_state("networkidle")
    tokyo_count = page.locator("tbody tr").count()

    assert tokyo_count <= all_count, "Tokyo filter should return fewer or equal items"
    assert tokyo_count > 0, "Tokyo filter returned no items"


def test_inventory_category_filter(page: Page):
    page.goto(f"{BASE}/inventory")
    page.wait_for_load_state("networkidle")

    page.select_option("select >> nth=2", label="Sensors")
    page.wait_for_load_state("networkidle")
    rows = page.locator("tbody tr")
    assert rows.count() > 0


def test_inventory_search(page: Page):
    page.goto(f"{BASE}/inventory")
    page.wait_for_load_state("networkidle")

    search = page.locator("input[type='text']").first
    search.fill("sensor")
    page.wait_for_timeout(300)
    rows = page.locator("tbody tr")
    assert rows.count() > 0, "Search for 'sensor' returned no rows"


def test_inventory_status_badges_visible(page: Page):
    page.goto(f"{BASE}/inventory")
    page.wait_for_load_state("networkidle")
    badges = page.locator(".badge, [class*='badge']")
    assert badges.count() > 0, "No status badges found in inventory"
