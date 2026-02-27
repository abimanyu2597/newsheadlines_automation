import csv
import datetime as dt
from pathlib import Path
from urllib.parse import urljoin

from playwright.sync_api import sync_playwright

BASE = "https://news.ycombinator.com/"

def ts():
    return dt.datetime.now().strftime("%Y%m%d_%H%M%S")

def scrape_hn():
    rows = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(BASE, wait_until="domcontentloaded", timeout=30000)

        page.wait_for_selector("tr.athing", timeout=20000)
        items = page.locator("tr.athing")
        count = min(items.count(), 25)

        for i in range(count):
            it = items.nth(i)
            rank = it.locator("span.rank").inner_text().strip().replace(".", "")
            title_el = it.locator("span.titleline a").first
            title = title_el.inner_text().strip()
            href = title_el.get_attribute("href") or ""
            link = urljoin(BASE, href)

            rows.append({
                "rank": rank,
                "title": title,
                "link": link,
                "source": "Hacker News",
                "scraped_at": dt.datetime.now().isoformat(timespec="seconds")
            })

        browser.close()
    return rows

def save_csv(rows, out_path: Path):
    out_path.parent.mkdir(exist_ok=True)
    with out_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["rank", "title", "link", "source", "scraped_at"])
        w.writeheader()
        w.writerows(rows)

def main():
    rows = scrape_hn()
    out = Path(__file__).parent / "outputs" / f"headlines_{ts()}.csv"
    save_csv(rows, out)
    print(f"✅ Saved {len(rows)} headlines to: {out}")

if __name__ == "__main__":
    main()