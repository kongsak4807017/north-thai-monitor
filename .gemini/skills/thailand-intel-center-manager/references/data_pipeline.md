# Data Pipeline & Scraping Guide

## RSS & Smart Scraping
The system uses `feedparser` for standard RSS and `BeautifulSoup` (bs4) with `lxml` for HTML fallback.

### Key Logic:
1.  **Standard RSS:** Primary source.
2.  **HTML Fallback:** If no RSS found, scans for `<a>` tags with titles > 30 chars.
3.  **Thai Encoding:** Always use `response.read()` (bytes) before parsing to let the parser detect TIS-620 or UTF-8.

### Adding New Sources:
Use the `settings/sources/add` API. It automatically classifies based on URL patterns (Facebook vs RSS).
