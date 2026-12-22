"""Optional browser smoke test. Requires Playwright with Chromium installed."""
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "screenshots"
OUT.mkdir(exist_ok=True)
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1260, "height": 860})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto((ROOT / "docs" / "index.html").as_uri())
    result = page.locator("#result")
    expect(result).to_contain_text("SQL02 / inspect")
    page.screenshot(path=OUT / "match.png", full_page=True)
    for name, expected in [("CSV", "PY07 / inspect"), ("Ambiguous", "Needs clarification"),
                           ("Unrelated", "No reliable match")]:
        page.get_by_role("button", name=name, exact=True).click()
        expect(result).to_contain_text(expected)
        page.screenshot(path=OUT / f"{name.lower()}.png", full_page=True)
    page.set_viewport_size({"width": 390, "height": 820})
    page.get_by_role("button", name="SQLite", exact=True).click()
    expect(result).to_contain_text("SQL02 / inspect")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.screenshot(path=OUT / "mobile.png", full_page=True)
    assert not errors, errors
    browser.close()
