import requests
import pandas as pd
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin

# Corrected input file path (no double .xlsx)
input_excel = r'C:\Users\abhis\Desktop\movies\ericsson\ericsson excel sheet\all_ericsson_equipment.xlsx'
df = pd.read_excel(input_excel)
if 'Internal Photo Link' not in df.columns:
    df['Internal Photo Link'] = ''

# Keywords for "internal photo"
internal_photo_keywords = [
    'internal photo', 'Internal Photos', 'INTERNAL PHOTOS', 'intphoto', 'INTPhoto',
    'INTERNALPHOTO', 'int_photo', 'internalphoto', 'InternalPhoto', 'INT_PHOTO'
]
internal_photo_regex = re.compile('|'.join(internal_photo_keywords), re.IGNORECASE)
# Regex for finding PDFs
pdf_regex = re.compile(r'.*\.pdf$', re.IGNORECASE)

for idx, row in df.iterrows():
    # Get the FCC-ID Link from column name
    page_url = row['FCC-ID Link']
    pdf_link_found = None
    try:
        # Open the initial page
        r1 = requests.get(page_url, timeout=15)
        soup1 = BeautifulSoup(r1.text, 'html.parser')

        # Step 1: Find all 'a' tags with internal photo keyword
        internal_photo_page_link = None
        for a in soup1.find_all('a', href=True):
            if internal_photo_regex.search(a.text) or internal_photo_regex.search(a['href']):
                # filter to skip 'External Photos' links
                if 'external' not in a.text.lower():
                    internal_photo_page_link = urljoin(page_url, a['href'])
                    break
        if not internal_photo_page_link:
            df.at[idx, 'Internal Photo Link'] = 'Not found'
            continue

        # Step 2: Open the internal photo page and scan for PDF link
        r2 = requests.get(internal_photo_page_link, timeout=15)
        soup2 = BeautifulSoup(r2.text, 'html.parser')
        pdf_links = []
        for a in soup2.find_all('a', href=True):
            href = a['href']
            link_text = a.get_text(strip=True)
            # Check both text (Download PDF, PDF) and href for '.pdf'
            if pdf_regex.search(href) or 'pdf' in link_text.lower():
                full_link = urljoin(internal_photo_page_link, href)
                pdf_links.append(full_link)
        # Save all found PDFs, or a 'PDF not found' marker
        df.at[idx, 'Internal Photo Link'] = ', '.join(pdf_links) if pdf_links else 'PDF not found'

    except Exception as e:
        print(f'Error for URL {page_url}: {e}')
        df.at[idx, 'Internal Photo Link'] = 'Error'

output_excel = r'C:\Users\abhis\Desktop\movies\ericsson\ericsson excel sheet\all_ericsson_equipment.xlsx'
df.to_excel(output_excel, index=False)
print(f'Results saved to {output_excel}')
