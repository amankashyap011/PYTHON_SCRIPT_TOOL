import pandas as pd
import requests
from bs4 import BeautifulSoup

# Excel file containing URLs (update to .xlsx if needed)
input_excel = r'C:\Users\abhis\Desktop\movies\nokia_excelsheet\ALL_Nokia_network&solution_excelsheet\ALL_Nokia_network&solution_excelsheet.xlsx'
urls_df = pd.read_excel(input_excel)

# Adjust column name if needed; assuming first column
url_list = urls_df.iloc[:, 0].tolist()

results = []

for url in url_list:
    try:
        response = requests.get(url, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Find Application Details table (example from image)
        table = soup.find('div', class_='well').find('table', class_='table')
        
        equipment_value = None
        for row in table.find_all('tr'):
            cells = row.find_all('td')
            if len(cells) > 1 and "Equipment" in cells[0].text:
                equipment_value = cells[1].text.strip()
                break

        # Check for 4G or 5G in equipment value
        if equipment_value and ('4G' in equipment_value or '5G' in equipment_value):
            results.append({'URL': url, 'Equipment': equipment_value})
    
    except Exception as e:
        print(f"Error processing {url}: {e}")

# Save URLs with 4G/5G to new Excel in the specified folder
output_excel = r'C:\Users\abhis\Desktop\movies\nokia_excelsheet\ALL_Nokia_network&solution_excelsheet\ALL_Nokia_4G_5G_URLs.xlsx'
pd.DataFrame(results).to_excel(output_excel, index=False)
print(f"Filtered URLs saved to {output_excel}")
