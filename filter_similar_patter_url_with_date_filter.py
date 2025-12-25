import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime

url = "https://fcc.report/company/ericsson"
response = requests.get(url)
soup = BeautifulSoup(response.text, 'html.parser')

base_pattern = "https://fcc.report/FCC-ID/"
records = []

# Locate main table body containing results
table = soup.find('table', class_='table')
if table:
    rows = table.find('tbody').find_all('tr') if table.find('tbody') else table.find_all('tr')
    for row in rows:
        cols = row.find_all('td')
        if not cols or len(cols) < 2:
            continue

        # Extract date and parse it
        date_str = cols[0].text.strip()
        try:
            date_parsed = datetime.strptime(date_str.split()[0], "%Y-%m-%d")
        except Exception:
            continue

        if date_parsed.year >= 2015:
            a_tag = cols[1].find('a', href=True)
            if a_tag:
                href = a_tag['href']
                if href.startswith(base_pattern):
                    link = href
                elif href.startswith("/FCC-ID/"):
                    link = "https://fcc.report" + href
                else:
                    continue
                # Append tuple (link, year)
                records.append({"FCC-ID Link": link, "Year": date_parsed.year})

df = pd.DataFrame(records)
output_path = r'C:\Users\abhis\Desktop\movies\ericsson\ericsson excel sheet\all_ericsson.xlsx'
df.to_excel(output_path, index=False)
print(f"Extracted links and years saved to {output_path}")
