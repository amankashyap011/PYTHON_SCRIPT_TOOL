import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

base_url = "https://www.courtlistener.com/?q=&type=r&order_by=dateFiled%20desc&available_only=on&nature_of_suit=830&party_name=qualcomm"

links = []
visited_pages = set()
max_retries = 3
max_pages = 100  # Safety limit to avoid infinite loops

# Browser-like headers to avoid 403 Forbidden errors
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                  '(KHTML, like Gecko) Chrome/118.0.5993.90 Safari/537.36',
    'Accept-Language': 'en-US,en;q=0.9',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Referer': 'https://www.google.com/'
}

def get_full_docket_links(soup):
    base_pattern = "/docket/"
    collected_links = []
    for a_tag in soup.find_all('a', href=True):
        href = a_tag['href']
        if href.startswith(base_pattern):
            full_url = "https://www.courtlistener.com" + href
            collected_links.append(full_url)
    return collected_links

def fetch_url(url):
    retries = 0
    while retries < max_retries:
        try:
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            return response
        except requests.exceptions.RequestException as e:
            print(f"Error fetching {url}: {e}. Retrying ({retries+1}/{max_retries})...")
            retries += 1
            time.sleep(3)  # Retry delay
    print(f"Failed to fetch {url} after {max_retries} retries.")
    return None

next_page_url = base_url
pages_scraped = 0

while next_page_url and pages_scraped < max_pages:
    if next_page_url in visited_pages:
        print("Already visited this page, stopping to avoid loop.")
        break

    print(f"Scraping page: {next_page_url}")
    visited_pages.add(next_page_url)

    response = fetch_url(next_page_url)
    if response is None:
        print("Stopping due to repeated fetch errors.")
        break

    soup = BeautifulSoup(response.text, 'html.parser')
    links.extend(get_full_docket_links(soup))

    next_tag = soup.find('a', {'rel': 'next'})
    if next_tag and next_tag.get('href'):
        next_page_url = 'https://www.courtlistener.com' + next_tag['href']
    else:
        next_page_url = None

    pages_scraped += 1

    # Polite delay of 30 seconds between requests to limit to 2 requests per minute
    time.sleep(30)

# Remove duplicates before saving
links = list(set(links))

df = pd.DataFrame({'QUALCOMM Docket Links': links})
output_path = r'G:\My Drive\COURT_LISTENER\QUALCOMM\QUALCOMM_EXCEL_SHEET\all_QUALCOMM_LISTENER.xlsx'
df.to_excel(output_path, index=False)
print(f"Extracted links saved to {output_path}")
