from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
import time
import random
import os
from datetime import datetime

def scrape_beforward_selenium(max_pages=3, min_year=2018):
    all_cars = []
    
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
    
    driver = None
    try:
        print("🚀 Starting Chrome...")
        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
        
        url = f"https://www.beforward.jp/stocklist/mfg_year_from={min_year}/"
        print(f"🌐 Opening: {url}")
        driver.get(url)
        time.sleep(8)
        
        for page_num in range(1, max_pages + 1):
            print(f"📄 Scraping page {page_num}...")
            
            car_elements = driver.find_elements(By.CSS_SELECTOR, "div[class*='car'], tr, .stocklist-item, article")
            print(f"   Found {len(car_elements)} potential listings")
            
            for car in car_elements:
                try:
                    # Title & Year
                    title = "N/A"
                    title_elems = car.find_elements(By.TAG_NAME, "h4") or car.find_elements(By.CSS_SELECTOR, ".make-model, strong")
                    if title_elems:
                        title = title_elems[0].text.strip()
                    
                    year = None
                    year_elems = car.find_elements(By.CSS_SELECTOR, ".year, .mfg-year")
                    if year_elems:
                        year_text = year_elems[0].text.strip()
                        year_digits = ''.join(filter(str.isdigit, year_text))
                        year = int(year_digits) if year_digits else None
                    
                    # Price
                    price = None
                    price_elems = car.find_elements(By.CSS_SELECTOR, ".price, .car-price, strong")
                    if price_elems:
                        price_text = price_elems[0].text.strip()
                        price = float(''.join(filter(str.isdigit, price_text))) if any(c.isdigit() for c in price_text) else None
                    
                    # Other specs (this is the new improvement)
                    specs_text = car.text.lower()
                    mileage = engine = fuel = transmission = body_type = None
                    
                    if 'km' in specs_text:
                        mileage = specs_text.split('km')[0].split()[-1] + ' km'
                    if 'cc' in specs_text:
                        engine = specs_text.split('cc')[0].split()[-1] + ' cc'
                    if any(x in specs_text for x in ['petrol', 'diesel', 'hybrid', 'electric']):
                        fuel = next((x for x in ['petrol', 'diesel', 'hybrid', 'electric'] if x in specs_text), None)
                    if any(x in specs_text for x in ['at', 'mt', 'cvt']):
                        transmission = 'AT' if 'at' in specs_text else 'MT'
                    if any(x in specs_text for x in ['sedan', 'suv', 'hatchback', 'wagon', 'truck']):
                        body_type = next((x for x in ['sedan', 'suv', 'hatchback', 'wagon', 'truck'] if x in specs_text), None)
                    
                    # Link
                    link = None
                    links = car.find_elements(By.TAG_NAME, "a")
                    for l in links:
                        href = l.get_attribute("href")
                        if href and "/id/" in href:
                            link = href
                            break
                    
                    if price and year and title != "N/A":
                        car_data = {
                            "title": title,
                            "year": year,
                            "price_usd": price,
                            "mileage": mileage,
                            "engine_cc": engine,
                            "fuel_type": fuel,
                            "transmission": transmission,
                            "body_type": body_type,
                            "source": "BE FORWARD",
                            "listing_url": link,
                            "scraped_at": datetime.now().isoformat()
                        }
                        all_cars.append(car_data)
                except:
                    continue
            
            print(f"   Extracted {len(all_cars)} cars so far")
            
            # Next page
            try:
                next_buttons = driver.find_elements(By.CSS_SELECTOR, "a.next, .pagination-next, li.next a")
                if next_buttons:
                    driver.execute_script("arguments[0].click();", next_buttons[0])
                    time.sleep(random.uniform(5, 8))
                else:
                    break
            except:
                break
                
    finally:
        if driver:
            driver.quit()
    
    final_df = pd.DataFrame(all_cars)
    final_df.to_csv("data/raw/beforward_combined.csv", index=False)
    print(f"\n✅ Successfully scraped {len(final_df)} cars!")
    print(final_df.head())
    return final_df

if __name__ == "__main__":
    os.makedirs("data/raw", exist_ok=True)
    scrape_beforward_selenium(max_pages=3)
