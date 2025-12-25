import os
import re
import pandas as pd
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time

EXCEL_PATH = r'G:\My Drive\Ebay\Autoparts\Radar_Sensors\autoparts24_sensor_radar.xlsx'

def clean_filename(name, maxlen=60):
    safe = re.sub(r'[\\/*?:"<>|]', "_", name)
    return safe.strip()[:maxlen]

def make_driver():
    options = Options()
    options.add_argument('--headless')
    options.add_argument('--window-size=1920,1080')
    options.add_argument('--disable-blink-features=AutomationControlled')
    service = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=service, options=options)

def extract_products_with_bs(html):
    soup = BeautifulSoup(html, 'html.parser')
    ul = soup.find('ul', class_='productList__list bgc--light')
    products = []
    if not ul:
        return products
    for li in ul.find_all('li', recursive=False):
        data = {}
        title_div = li.find('div', class_='productList__title')
        data['Title'] = title_div.get_text(strip=True) if title_div else li.get_text(strip=True).split('\n')[0]
        img = li.find('img', class_='visual')
        if img and img.has_attr('src'):
            data['ImageURL'] = img['src']
        else:
            data['ImageURL'] = None
        for info_li in li.find_all('li', class_='productInfo__item'):
            text = info_li.get_text(strip=True)
            if ':' in text:
                key, val = text.split(':', 1)
                data[key.strip()] = val.strip()
        products.append(data)
    return products

def scrape_all_bs():
    driver = make_driver()
    page_num = 1
    max_pages = 147
    all_products = []
    while page_num <= max_pages:
        url = f"https://www.autoparts-24.com/parts/sensor-radar/{page_num}/?q=&type=&sort=&kmMin=0&kmMax=812560&priceMin=159&priceMax=350&yearMinValue=1999&yearMin=2018&yearMax=2025&keyword="
        print(f"Loading page {page_num} ...")
        driver.get(url)
        try:
            WebDriverWait(driver, 50).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "ul.productList__list.bgc--light"))
            )
            time.sleep(50)
        except Exception as e:
            print(f"Page {page_num} load failed: {e}")

        products = extract_products_with_bs(driver.page_source)
        if products:
            print(f"Page {page_num} scraped {len(products)} products")
            all_products.extend(products)
        else:
            print(f"Page {page_num} no products found")

        # Save after each page
        keys = set(key for p in all_products for key in p.keys())
        df = pd.DataFrame(all_products, columns=sorted(keys))
        df.to_excel(EXCEL_PATH, index=False)

        page_num += 1

    driver.quit()
    print("Scraping completed.")

if __name__ == "__main__":
    scrape_all_bs()
