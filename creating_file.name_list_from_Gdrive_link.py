from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
import pandas as pd
import time
import os

# Set up Selenium options
chrome_options = Options()
chrome_options.add_argument('--headless')
chrome_options.add_argument('--window-size=1920,1080')
driver = webdriver.Chrome(options=chrome_options)

# Open the Google Drive folder link
folder_url = " https://drive.google.com/drive/folders/1xa9muzwwl2k-Ba5Sq-KC5NdwRNgWzoJQ?usp=sharing "
driver.get(folder_url)
time.sleep(200)  # Wait for Google Drive to fully load

file_names = set()

# Try extracting using aria-label from list item
elements = driver.find_elements(By.XPATH, '//div[@role="main"]//div[@role="listitem"]')
for elem in elements:
    label = elem.get_attribute("aria-label")
    if label:
        file_names.add(label)

# If nothing is found, use a fallback with a span query
if not file_names:
    elements = driver.find_elements(By.XPATH, '//div[@role="main"]//span')
    for elem in elements:
        text = elem.text
        # Google Drive file names are usually not empty and don't contain only spaces
        if text and len(text.strip()) > 2:
            file_names.add(text.strip())

driver.quit()

# Filter possible repeating UI elements and short junk
file_names = [f for f in file_names if f.lower() not in ['search', 'folders', 'files'] and len(f) > 2]

# Export to Excel if any files found
if file_names:
    df = pd.DataFrame({'File Name': sorted(file_names)})
    output_dir = r'C:\Users\abhis\Desktop\movies\nokia_excelsheet'
    os.makedirs(output_dir, exist_ok=True)
    excel_path = os.path.join(output_dir, 'DriveFiles16.xlsx')
    df.to_excel(excel_path, index=False, sheet_name='Files')
    print(f"Saved {len(df)} file names to {excel_path}")
else:
    print("No file names found. The folder might be empty, or Google Drive's code/layout has changed.")

