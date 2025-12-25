import os
import re
import pandas as pd
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

EXCEL_PATH = r'G:\My Drive\Ebay\Autoparts\Radar_Sensors\autoparts24_sensor_radar.xlsx'
IMG_FOLDER = r'G:\My Drive\Ebay\Autoparts\Radar_Sensors\Radar_sensor_product_image'
os.makedirs(IMG_FOLDER, exist_ok=True)

# File name cleaner
clean_filename = lambda name: re.sub(r'[\\/:*?"<>|]', '_', name).strip()

def make_driver():
    options = Options()
    options.add_argument('--headless')
    options.add_argument('--window-size=1920,1080')
    return webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

def scrape_products():
    driver = make_driver()
    all_rows = []
    base_url = 'https://www.autoparts-24.com/parts/sensor-radar/'
    page_num = 1
    while True:
        url = f'{base_url}{page_num}/?q=&type=&sort=&kmMin=0&kmMax=812560&priceMin=159&priceMax=350&yearMinValue=1999&yearMin=2018&yearMax=2025&keyword='
        driver.get(url)
        try:
            ul = WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'ul.productList__list.bgc--light'))
            )
            products = ul.find_elements(By.CSS_SELECTOR, 'li.productList__item.product_info_container')
        except Exception:
            break
        if not products:
            break
        for prod in products:
            try:
                title = prod.find_element(By.CSS_SELECTOR, '.link---productList__title').text.strip()
                img_elem = prod.find_element(By.CSS_SELECTOR, '.productList__visual img')
                img_url = img_elem.get_attribute('src')
                info_dict = {}
                info_items = prod.find_elements(By.CSS_SELECTOR, 'li.productInfo__item')
                for info in info_items:
                    if ':' in info.text:
                        key, val = info.text.split(':', 1)
                        info_dict[key.strip()] = val.strip()
                # Save image
                img_filename = os.path.join(IMG_FOLDER, clean_filename(title) + '.jpg')
                if img_url and img_url.startswith('http'):
                    try:
                        img_data = requests.get(img_url, timeout=10).content
                        with open(img_filename, 'wb') as f: f.write(img_data)
                    except Exception: pass
                row = {'Title': title}
                row.update(info_dict)
                all_rows.append(row)
            except Exception as e:
                print(f"Product skipped: {e}")
        page_num += 1
    driver.quit()
    # Make DataFrame/all columns
    columns = sorted({k for r in all_rows for k in r.keys()})
    df = pd.DataFrame(all_rows, columns=columns)
    df.to_excel(EXCEL_PATH, index=False)
    print(f"Done! Excel saved at: {EXCEL_PATH}")

if __name__ == '__main__':
    scrape_products()
