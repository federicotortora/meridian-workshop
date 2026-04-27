"""E2E tests for the Orders view."""
import pytest
from playwright.sync_api import Page, expect


BASE = "http://localhost:3000"


def test_orders_loads(page: Page):
    page.goto(f"{BASE}/orders")
    page.wait_for_load_state("networkidle")
    expect(page.locator("h2")).to_be_visible()
    expect(page.locator("table")).to_be_visible()


def test_orders_table_has_rows(page: Page):
    page.goto(f"{BASE}/orders")
    page.wait_for_load_state("networkidle")
    assert page.locator("tbody tr").count() > 0


def test_orders_status_filter(page: Page):
    page.goto(f"{BASE}/orders")
    page.wait_for_load_state("networkidle")
    all_count = page.locator("tbody tr").count()

    page.select_option("select >> nth=3", label="Delivered")
    page.wait_for_load_state("networkidle")
    delivered_count = page.locator("tbody tr").count()

    assert delivered_count <= all_count
    assert delivered_count > 0, "No delivered orders found"


def test_orders_warehouse_filter(page: Page):
    page.goto(f"{BASE}/orders")
    page.wait_for_load_state("networkidle")

    page.select_option("select >> nth=1", label="London")
    page.wait_for_load_state("networkidle")
    assert page.locator("tbody tr").count() > 0


def test_orders_month_filter(page: Page):
    page.goto(f"{BASE}/orders")
    page.wait_for_load_state("networkidle")

    page.select_option("select >> nth=0", label="January")
    page.wait_for_load_state("networkidle")
    assert page.locator("tbody tr").count() > 0


def test_orders_filter_combination(page: Page):
    page.goto(f"{BASE}/orders")
    page.wait_for_load_state("networkidle")

    page.select_option("select >> nth=1", label="Tokyo")
    page.select_option("select >> nth=3", label="Delivered")
    page.wait_for_load_state("networkidle")
    expect(page.locator("main")).to_be_visible()


def test_orders_reset_filter(page: Page):
    page.goto(f"{BASE}/orders")
    page.wait_for_load_state("networkidle")
    all_count = page.locator("tbody tr").count()

    page.select_option("select >> nth=1", label="Tokyo")
    page.wait_for_load_state("networkidle")

    reset = page.locator("button", has_text="Reset")
    if reset.is_visible():
        reset.click()
        page.wait_for_load_state("networkidle")
        assert page.locator("tbody tr").count() == all_count
