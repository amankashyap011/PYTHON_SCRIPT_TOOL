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

EXCEL_INPUT = r'G:\My Drive\Ebay\Autoparts\Radar_Sensors\Autoparts_page_URL\sensor_radar_urls.xlsx'
EXCEL_OUTPUT = r'G:\My Drive\Ebay\Autoparts\Radar_Sensors\scraped_products_for_page_by_page.xlsx'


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


def scrape_from_excel():
    df_urls = pd.read_excel(EXCEL_INPUT, usecols=[0])
    urls = df_urls.iloc[:, 0].dropna().tolist()
    driver = make_driver()
    all_products = []
    zero_product_urls = []  # <-- New list to store URLs with 0 products

    for idx, url in enumerate(urls):
        print(f"Processing URL {idx+1}/{len(urls)}: {url}")
        try:
            driver.get(str(url))
            WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "ul.productList__list.bgc--light"))
            )
            time.sleep(2)
            products = extract_products_with_bs(driver.page_source)
            for prod in products:
                prod['SourceURL'] = url
            print(f"  - Found {len(products)} products")
            all_products.extend(products)
            # Save incrementally
            if all_products:
                keys = set(key for p in all_products for key in p.keys())
                df = pd.DataFrame(all_products, columns=sorted(keys))
                os.makedirs(os.path.dirname(EXCEL_OUTPUT), exist_ok=True)
                df.to_excel(EXCEL_OUTPUT, index=False)
            if len(products) == 0:
                zero_product_urls.append({'URL': url})
        except Exception as e:
            print(f"Error for {url}: {e}")

    # Save URLs with zero products to a separate Excel sheet
    if zero_product_urls:
        zero_url_path = os.path.join(os.path.dirname(EXCEL_OUTPUT), "0_product_URL.xlsx")
        df_zero = pd.DataFrame(zero_product_urls)
        df_zero.to_excel(zero_url_path, index=False)
        print(f"Saved 0-product URLs at: {zero_url_path}")

    driver.quit()
    print("Scraping completed.")
    print(f"Total products extracted: {len(all_products)}")
    print(f"Excel saved at: {EXCEL_OUTPUT}")

if __name__ == "__main__":
    scrape_from_excel()
