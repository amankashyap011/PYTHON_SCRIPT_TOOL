# -*- coding: utf-8 -*-
"""
CourtListener PDF downloader & renamer (final version).

- Reads CourtListener docket URLs from Excel column: 'QUALCOMM Docket Links'
- Loads each docket page with browser-like headers
- Extracts FULL citation from the header (Screenshot 2)
- Finds every PDF link on the page
- For each PDF, takes the text from the nearest previous <p> tag (Screenshot 3)
- Saves to G:\My Drive\COURT_LISTENER\QUALCOMM\PDF with filename:
    <FULL CITATION>_<P TEXT>.pdf
"""

import os
import re
import time
import requests
import pandas as pd
from bs4 import BeautifulSoup

# --------------------------- CONFIG ---------------------------

EXCEL_PATH = r'G:\My Drive\COURT_LISTENER\QUALCOMM\QUALCOMM_EXCEL_SHEET\QUALCOMM_all_COURT_LISTENER.xlsx'  # <-- set exact file
COLUMN_NAME = 'QUALCOMM Docket Links'
PDF_SAVE_DIR = r'G:\My Drive\COURT_LISTENER\QUALCOMM\PDF'

REQUEST_PAUSE = 0.7
TIMEOUT = 45

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/121.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Referer": "https://www.courtlistener.com/",
    "Connection": "keep-alive",
}

# ------------------------- UTILITIES --------------------------

def ensure_dir(path: str):
    os.makedirs(path, exist_ok=True)

def clean_filename(text: str) -> str:
    if not text:
        return "Document"
    text = re.sub(r'[\\/*?:"<>|]', "_", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:170]

def absolutize(href: str) -> str:
    if href.startswith("http://") or href.startswith("https://"):
        return href
    return "https://www.courtlistener.com" + href

def get_soup(url: str) -> BeautifulSoup:
    r = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
    r.raise_for_status()
    return BeautifulSoup(r.text, "html.parser")

# ---------------------- EXTRACTION LOGIC ----------------------

def extract_citation(soup: BeautifulSoup) -> str:
    # Exact selector from the header area (Screenshot 2)
    node = soup.select_one("span.meta-data-value.select-all")
    if node and node.get_text(strip=True):
        return node.get_text(strip=True)

    # Fallbacks for variant layouts
    for sel in [
        "div.meta-data span.meta-data-value",
        "span.meta-data-value",
        "div.round-bottom .meta-data .meta-data-value",
    ]:
        n = soup.select_one(sel)
        if n and n.get_text(strip=True):
            return n.get_text(strip=True)

    return "Unknown Case"

def nearest_label_for_pdf(anchor: BeautifulSoup) -> str:
    """
    Your requirement: label is strictly the text of the nearest previous <p> tag.
    """
    prev_p = anchor.find_previous("p")
    if prev_p and prev_p.get_text(strip=True):
        return prev_p.get_text(strip=True)
    return "Document"

def find_all_pdf_links_with_labels(soup: BeautifulSoup):
    """
    Return list of (absolute_pdf_url, label_from_prev_p).
    Scans common docket containers, then falls back to the whole page.
    """
    results, seen = [], set()

    # Look in common containers
    containers = soup.select(
        "div.recap-documents, div.fake-table, div.row.recap-documents, div.entry-row, div.btn-group"
    )
    for box in containers:
        for a in box.find_all("a", href=True):
            href = a["href"]
            if ".pdf" in href.lower():
                full = absolutize(href)
                if full in seen:
                    continue
                seen.add(full)
                label = nearest_label_for_pdf(a)
                results.append((full, label))

    # Fallback: any PDF link on the page
    if not results:
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if href.lower().endswith(".pdf") or ".pdf?" in href.lower():
                full = absolutize(href)
                if full in seen:
                    continue
                seen.add(full)
                label = nearest_label_for_pdf(a)
                results.append((full, label))

    return results

# ---------------------- DOWNLOAD HANDLER ----------------------

def download_pdf(pdf_url: str, save_dir: str, filename: str):
    ensure_dir(save_dir)
    target = os.path.join(save_dir, filename)
    # Skip if already exists and non-empty
    if os.path.exists(target) and os.path.getsize(target) > 0:
        print(f"Exists, skipping: {filename}")
        return
    try:
        resp = requests.get(pdf_url, headers=HEADERS, timeout=TIMEOUT)
        resp.raise_for_status()
        with open(target, "wb") as f:
            f.write(resp.content)
        print(f"Saved: {filename}")
    except Exception as e:
        print(f"Failed downloading {pdf_url}: {e}")

# -------------------------- DRIVER ---------------------------

def process_docket(url: str):
    print(f"\nProcessing docket: {url}")
    try:
        soup = get_soup(url)
    except Exception as e:
        print(f"Failed to load {url}: {e}")
        return

    citation = extract_citation(soup)
    files = find_all_pdf_links_with_labels(soup)

    if not files:
        print(f"No PDFs found on page: {url}")
        return

    base = clean_filename(citation)
    for pdf_url, label in files:
        label_clean = clean_filename(label)
        filename = f"{base}_{label_clean}.pdf"
        download_pdf(pdf_url, PDF_SAVE_DIR, filename)
        time.sleep(REQUEST_PAUSE)

def main():
    if not os.path.exists(EXCEL_PATH):
        raise FileNotFoundError(f"Excel not found: {EXCEL_PATH}")

    df = pd.read_excel(EXCEL_PATH)
    if COLUMN_NAME not in df.columns:
        raise KeyError(f"Column '{COLUMN_NAME}' not found. Columns: {list(df.columns)}")

    urls = [u for u in df[COLUMN_NAME].dropna().astype(str) if u.strip()]
    if not urls:
        print("No URLs in Excel. Exiting.")
        return

    ensure_dir(PDF_SAVE_DIR)
    for url in urls:
        process_docket(url)
        time.sleep(REQUEST_PAUSE)

if __name__ == "__main__":
    main()
