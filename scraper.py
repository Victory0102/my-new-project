"""scraper.py

A simple example that scrapes a website for contact information (email addresses and phone numbers).
It uses ``requests`` to fetch the page and ``BeautifulSoup`` to parse the HTML.
Replace ``TARGET_URL`` with the actual site you want to scrape.

```bash
pip install requests beautifulsoup4
python scraper.py
```
"""

import re
import sys
from pathlib import Path

import requests
from bs4 import BeautifulSoup

# ----- Configuration -----------------------------------------------------
TARGET_URL = "https://example.com"  # <-- replace with the target site
OUTPUT_FILE = Path(__file__).with_name("contacts.txt")
# -----------------------------------------------------------------------

def fetch_page(url: str) -> str:
    """Download the page content (HTML) for *url*.
    Raises ``requests.HTTPError`` if the request fails.
    """
    resp = requests.get(url, timeout=15)
    resp.raise_for_status()
    return resp.text

def extract_emails(text: str) -> set[str]:
    """Return a set of e‑mail addresses found in *text* using a simple regex.
    """
    email_regex = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+")
    return set(email_regex.findall(text))

def extract_phones(text: str) -> set[str]:
    """Return a set of phone numbers (very permissive US‑style patterns).
    Adjust the regex for international formats if needed.
    """
    phone_regex = re.compile(r"\+?\d[\d\s().-]{7,}\d")
    return set(phone_regex.findall(text))

def parse_contacts(html: str) -> tuple[set[str], set[str]]:
    """Parse *html* with BeautifulSoup and extract e‑mail & phone data.
    """
    soup = BeautifulSoup(html, "html.parser")
    # Get all visible text – this is a quick‑and‑dirty approach.
    visible_text = soup.get_text(separator=" ")
    emails = extract_emails(visible_text)
    phones = extract_phones(visible_text)
    return emails, phones

def save_contacts(emails: set[str], phones: set[str], path: Path) -> None:
    """Write the discovered contacts to *path* (one per line, prefixed)."""
    with path.open("w", encoding="utf-8") as f:
        for e in sorted(emails):
            f.write(f"email: {e}\n")
        for p in sorted(phones):
            f.write(f"phone: {p}\n")
    print(f"Saved {len(emails)} e‑mail(s) and {len(phones)} phone(s) to {path}")

def main() -> None:
    if len(sys.argv) > 1:
        # Allow overriding the target URL from the command line.
        target = sys.argv[1]
    else:
        target = TARGET_URL
    if target == "https://example.com":
        print("[WARN] TARGET_URL is still set to the example placeholder.")
        print("       Update it in the script or pass a real URL as an argument.")
    try:
        html = fetch_page(target)
    except Exception as exc:
        print(f"[ERROR] Failed to download {target}: {exc}")
        sys.exit(1)
    emails, phones = parse_contacts(html)
    save_contacts(emails, phones, OUTPUT_FILE)

if __name__ == "__main__":
    main()
