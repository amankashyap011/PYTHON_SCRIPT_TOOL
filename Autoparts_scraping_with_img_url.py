import os
import re
import time
import pandas as pd
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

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
        data['ImageURL'] = img['src'] if img and img.has_attr('src') else None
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
    max_pages = 147  # Adjust as needed
    all_products = []
    zero_product_urls = []

    while page_num <= max_pages:
        url = f"https://www.autoparts-24.com/parts/sensor-radar/{page_num}/?q=&type=&sort=&kmMin=0&kmMax=812560&priceMin=159&priceMax=350&yearMinValue=1999&yearMin=2018&yearMax=2025&keyword="
        print(f"Loading page {page_num} ...")
        driver.get(url)
        try:
            WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "ul.productList__list.bgc--light"))
            )
            time.sleep(3)
        except Exception as e:
            print(f"Page {page_num} load failed or no products: {e}")

        products = extract_products_with_bs(driver.page_source)
        print(f"Page {page_num} scraped {len(products)} products")

        if len(products) == 0:
            zero_product_urls.append({'URL': url})

        all_products.extend(products)

        # Save all products incrementally
        if all_products:
            keys = set(key for p in all_products for key in p.keys())
            df = pd.DataFrame(all_products, columns=sorted(keys))
            os.makedirs(os.path.dirname(EXCEL_PATH), exist_ok=True)
            df.to_excel(EXCEL_PATH, index=False)
        else:
            print("No products yet, still continuing...")

        page_num += 1

    # Save zero-product URLs separately
    if zero_product_urls:
        zero_product_path = os.path.join(os.path.dirname(EXCEL_PATH), "0_product_URL.xlsx")
        df_zero = pd.DataFrame(zero_product_urls)
        df_zero.to_excel(zero_product_path, index=False)
        print(f"Saved 0-product URLs at: {zero_product_path}")

    driver.quit()
    print("Scraping completed.")
    print(f"Total products extracted: {len(all_products)}")
    print(f"Excel saved at: {EXCEL_PATH}")

if __name__ == "__main__":
    scrape_all_bs()
