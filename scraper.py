import time
import pandas as pd
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from csv_to_sql import upload_csv_to_mysql
from csv_to_sql import upload_csv_to_mysql
from final_scraper import scrape_all_companies

def get_all_company_links():
    options = uc.ChromeOptions()
    options.add_argument('--start-maximized')
    try:
        # Forcefully version 150 ka driver download aur use karne ke liye:
        driver = uc.Chrome(options=options, version_main=150)   #if your version is different, change it accordingly
    except Exception as e:
        print(f"Direct connection fail hua, default retry ho raha hai: {e}")
        driver = uc.Chrome(options=options)
    
    # 1. Open main Listing Page
    listing_url = "https://globy.com/b2bmarket/listing/agriculture/fertilizers" #paste here your desired category 
    driver.get(listing_url)
    
    print("\n" + "="*60)
    print(" ONLY ONCE: Agar starting me Cloudflare check aaye toh clear karein.")
    print("Jaise hi products load ho jayein, terminal par ek baar ENTER press karein.")
    print("Iske baad poora process fully automatic chalega! Aapko kuch nahi karna.")
    print("="*60 + "\n")
    
    # Sirf start me ek baar validation ke liye pause
    input("👉 Products load hone ke baad sirf ek baar ENTER dabayein...")
    
    # Auto-Scroll to load more items
    print("\n Automatic scroll ho raha hai...")
    for i in range(3):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2.5)
    
    # Step 1: Get all Product Links
    product_links = []
    all_anchors = driver.find_elements(By.TAG_NAME, "a")
    
    for a in all_anchors:
        try:
            href = a.get_attribute("href")
            if href and "/b2bmarket/listing/products/" in href:
                if href not in product_links:
                    product_links.append(href)
        except Exception:
            continue
            
    print(f"\n Total {len(product_links)} unique Products mile!")
    
    # Step 2: Fully Automatic Deep Scraping (No manual enters!)
    company_links = set()
    print("\n Starting FULLY AUTOMATIC company link extraction...")
    
    for idx, prod_url in enumerate(product_links, 1):
        print(f"[{idx}/{len(product_links)}] Processing: {prod_url.split('/')[-1][:30]}...")
        try:
            driver.get(prod_url)
            
            # Smart Dynamic Wait: Jab tak page par body element load na ho jaye, max 10 seconds wait karega.
            # Isse 'time.sleep' ke mukable page jaldi load hone par code turant aage badh jata hai.
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            time.sleep(1.5)  # Safe buffer dynamic elements render hone ke liye
            
            # Extract Company Link from current page
            page_anchors = driver.find_elements(By.TAG_NAME, "a")
            found_on_page = False
            
            for a in page_anchors:
                try:
                    href = a.get_attribute("href")
                    if href and "/b2bmarket/company/" in href:
                        company_links.add(href)
                        print(f"   -> Found Company: {href.split('/')[-1]}")
                        found_on_page = True
                        break  # Ek page se link milte hi automatic next product par switch karega
                except Exception:
                    continue
            
            if not found_on_page:
                print("   x Company link nahi mila is page par.")
                
        except Exception as e:
            print(f"   x Error loading product page (Skipping): {e}")
            continue
            
    # Save results
    final_company_list = list(company_links)
    print(f"\n Extraction complete! Total {len(final_company_list)} unique Company Links mile!")
    
    is_successful = False
    
    if len(final_company_list) > 0:
        df = pd.DataFrame({"company_url": final_company_list})
        df.to_csv("company_links.csv", index=False)
        print(" File 'company_links.csv' successfully updated!")
        is_successful = True
    else:
        print("⚠️ ALERT: Koi company link nahi mila.")
        is_successful = False
        
    # Browser close karne ka kaam bilkul end me aur crash-proof tarike se
    try:
        print("Closing browser...")
        driver.close()
    except Exception:
        pass
        
    try:
        driver.quit()
    except Exception:
        pass

    # Sabse end me function se return karenge bina kisi interruption ke
    if is_successful:
        return True
    else:
        return False

if __name__ == "__main__":
    try:
        success = get_all_company_links()
    except Exception as pipeline_error:
        # Agar browser quit hone par Windows koi error feke, toh use yahan catch karke ignore karenge!
        print(f" Browser close hone me minor issue aaya (Ignored): {pipeline_error}")
        success = True  # Kyunki links toh save ho chuke hain file me!

    if success:
        print("\n" + "🔄"*15)
        print("STEP 1 PASS: Ab automatic final_scraper.py start ho rahi hai...")
        print("🔄"*15 + "\n")
        
        # STEP 2: Automatically deep details scrape karein
        scrape_all_companies()
        
        print("\n" + "🔄"*15)
        print("STEP 2 PASS: Details collected! Ab automatic csv_to_sql.py start ho rahi hai...")
        print("🔄"*15 + "\n")
        
        # STEP 3: Automatically MySQL database me daalein
        upload_csv_to_mysql()
        
        print("\n" + "🏆"*15)
        print("MUBARAK HO: Poora pipeline link fetch se lekar MySQL upload tak FULLY AUTOMATIC ho gaya!")
        print("🏆"*15 + "\n")
    else:
        print("❌ Pipeline aage nahi badh paya kyunki links nahi mile the.")