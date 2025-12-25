import requests
from bs4 import BeautifulSoup
import pandas as pd

# Step 1: Download the web page content
url = "https://www.courtlistener.com/?q=&type=r&order_by=dateFiled%20desc&available_only=on&nature_of_suit=830&party_name=qualcomm"
response = requests.get(url)
soup = BeautifulSoup(response.text, 'html.parser')

# Step 2: Extract all desired links
base_pattern = "https://www.courtlistener.com/docket/"
links = []
for a_tag in soup.find_all('a', href=True):
    href = a_tag['href']
    # Ensure absolute URL and pattern match
    if href.startswith(base_pattern):
        links.append(href)
    elif href.startswith("https://www.courtlistener.com/docket/"):
        full_url = "https://www.courtlistener.com/docket/" + href
        links.append(full_url)

# Step 3: Create a DataFrame and save to Excel
df = pd.DataFrame({'FCC-ID Links': links})

output_path = r'G:\My Drive\COURT_LISTENER\QUALCOMM\QUALCOMM_EXCEL_SHEET\all_QUALCOMM_LISTENER.xlsx'
df.to_excel(output_path, index=False)
print(f"Extracted links saved to {output_path}")
