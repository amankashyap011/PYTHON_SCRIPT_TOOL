import pandas as pd
import requests
from bs4 import BeautifulSoup

excel_path = r'C:\Users\abhis\Desktop\movies\ericsson\ericsson excel sheet\all_ericsson.xlsx'
df = pd.read_excel(excel_path)

def get_equipment_from_url(url):
    try:
        # Increase timeout to 25 seconds
        response = requests.get(url, timeout=25)
        soup = BeautifulSoup(response.text, 'html.parser')
        # Use string= instead of text=
        app_header = soup.find('h2', string='Application Details:')
        if not app_header:
            return None
        app_table = app_header.find_next('table', class_='table')
        if not app_table:
            return None
        for row in app_table.find_all('tr'):
            tds = row.find_all('td')
            if len(tds) == 2 and tds[0].get_text(strip=True) == 'Equipment':
                return tds[1].get_text(strip=True)
        return None
    except Exception as e:
        print(f"Error for {url}: {e}")
        return None

equipment_names = []
for url in df['FCC-ID Link']:
    eq_name = get_equipment_from_url(url)
    equipment_names.append(eq_name)

df['Equipment_name'] = equipment_names
output_path = r'C:\Users\abhis\Desktop\movies\ericsson\ericsson excel sheet\all_ericsson_equipment.xlsx'
df.to_excel(output_path, index=False)
print(f"Updated sheet with Equipment data saved at {output_path}")
