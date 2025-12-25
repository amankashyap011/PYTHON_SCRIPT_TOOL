import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time
import openpyxl

# Change the path to your Excel file
file_path = r'G:\My Drive\Ebay\Jeep_product_keyword.xlsx'

# Load keywords from the first column of the first sheet
df = pd.read_excel(file_path)
keywords = df.iloc[:, 0].dropna().astype(str).tolist()

# Setup Selenium WebDriver (Chrome in headless mode)
options = webdriver.ChromeOptions()
options.add_argument('--headless')
options.add_argument('--disable-gpu')
driver = webdriver.Chrome(options=options)

# Load your existing workbook to add sheets
workbook = openpyxl.load_workbook(file_path)

for keyword in keywords:
    driver.get('https://www.ebay.com/')
    time.sleep(2)

    # Enter keyword in eBay search bar and submit
    search_bar = driver.find_element(By.ID, 'gh-ac')
    search_bar.clear()
    search_bar.send_keys(keyword)
    search_bar.send_keys(Keys.RETURN)
    time.sleep(5)  # Wait for results to load

    # Collect unique item URLs containing '/itm/'
    items = driver.find_elements(By.XPATH, "//a[contains(@href, '/itm/')]")
    urls = list(set([item.get_attribute('href') for item in items if item.get_attribute('href')]))

    # Prepare safe sheet name (max 31 chars, no special chars)
    safe_name = keyword[:31]
    for ch in ['\\', '/', '*', '[', ']', ':', '?']:
        safe_name = safe_name.replace(ch, '_')

    # Remove old sheet if exists
    if safe_name in workbook.sheetnames:
        std = workbook[safe_name]
        workbook.remove(std)
    
    # Create new sheet with the safe keyword as sheet name
    sheet = workbook.create_sheet(title=safe_name)

    # Write header
    sheet.cell(row=1, column=1, value='Keyword')
    sheet.cell(row=1, column=2, value='URL')

    # Write URLs with keyword
    for row_idx, url in enumerate(urls, start=2):
        sheet.cell(row=row_idx, column=1, value=keyword)
        sheet.cell(row=row_idx, column=2, value=url)

# Save workbook with new sheets
workbook.save(file_path)

driver.quit()

print("Ebay URLs extraction completed and saved in the Excel file.")
