"""Capture the real offline Streamlit interface; no cloud calls or secrets."""
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

def main():
    out = Path("screenshots")
    out.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 1100}, device_scale_factor=1)
        page.goto("http://127.0.0.1:8501", wait_until="domcontentloaded")
        expect(page.get_by_role("heading", name="Workforce Intelligence", exact=True)).to_be_visible(timeout=60000)
        page.get_by_role("button", name="Run query", exact=True).click()
        expect(page.get_by_role("heading", name="Vendor Spend", exact=True)).to_be_visible(timeout=60000)
        expect(page.get_by_text("Actual labour spend in the selected period; excludes non-labour fees.", exact=False)).to_be_visible()
        page.get_by_role("heading", name="Vendor Spend", exact=True).scroll_into_view_if_needed()
        page.wait_for_timeout(1200)
        page.screenshot(path=str(out / "01-query-results.png"), animations="disabled")
        page.get_by_role("heading", name="Workforce planning", exact=True).scroll_into_view_if_needed()
        page.wait_for_timeout(600)
        page.screenshot(path=str(out / "02-workforce-planning.png"), animations="disabled")
        page.get_by_role("heading", name="Cost sensitivity", exact=True).scroll_into_view_if_needed()
        page.wait_for_timeout(600)
        page.screenshot(path=str(out / "03-cost-sensitivity.png"), animations="disabled")
        browser.close()
if __name__ == "__main__":
    main()
