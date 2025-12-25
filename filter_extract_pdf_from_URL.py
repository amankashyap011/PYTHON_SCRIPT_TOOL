import pandas as pd
import requests
from bs4 import BeautifulSoup

# Input and output Excel file path
file_path = r'G:\My Drive\COURT_LISTENER\QUALCOMM\QUALCOMM_EXCEL_SHEET\all_QUALCOMM_LISTENER.xlsx'

# Read Excel file
df = pd.read_excel(file_path)

# Browser-like headers for requests
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                  '(KHTML, like Gecko) Chrome/118.0.5993.90 Safari/537.36',
    'Accept-Language': 'en-US,en;q=0.9'
}

def get_pdf_links(url):
    pdf_links = []
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        # Find all <a> tags with href ending with .pdf
        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href']
            if href.lower().endswith('.pdf'):
                # Make absolute URL if relative
                if href.startswith('http'):
                    pdf_links.append(href)
                else:
                    # Combine with base URL
                    from urllib.parse import urljoin
                    full_url = urljoin(url, href)
                    pdf_links.append(full_url)
    except Exception as e:
        print(f"Error fetching PDF links from {url}: {e}")
    return pdf_links

# Loop over each row and extract PDFs
for idx, row in df.iterrows():
    url = row.get('QUALCOMM Docket Links')
    if isinstance(url, str) and url.startswith('http'):
        print(f"Processing row {idx}, URL: {url}")
        pdfs = get_pdf_links(url)
        # Assign PDF links to new columns
        for i, pdf_link in enumerate(pdfs):
            col_name = f'PDF Link {i+1}'
            df.at[idx, col_name] = pdf_link
    else:
        print(f"Skipping invalid URL at row {idx}")

# Save updates back to Excel
df.to_excel(file_path, index=False)
print(f"Updated Excel saved to {file_path}")
