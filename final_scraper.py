import time
import os
import pandas as pd
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def scrape_all_companies():
    if not os.path.exists("company_links.csv"):
        print("Error: 'company_links.csv' file nahi mili! Pehle links wala script chalayein.")
        return
    
    df_links = pd.read_csv("company_links.csv")
    urls = df_links['company_url'].tolist()
    
    if not urls:
        print("CSV file mein koi links nahi hain.")
        return
        
    print(f"Total {len(urls)} company links par final targeted scraping shuru ho rahi hai...\n")
    
    # Setup undetected-chromedriver with version 150 target
    options = uc.ChromeOptions()
    options.add_argument('--start-maximized')
    
    print("Chrome browser version 150 ke sath launch ho raha hai...")
    try:
        driver = uc.Chrome(options=options, version_main=150)
    except Exception as e:
        print(f"Direct connection fail hua, default retry ho raha hai: {e}")
        driver = uc.Chrome(options=options)
    
    all_company_data = []
    
    try:
        for index, url in enumerate(urls, 1):
            print("\n" + "="*50)
            print(f"[{index}/{len(urls)}] Opening Company Page: {url}")
            print("="*50)
            
            driver.get(url)
            
            # --- FULLY AUTOMATIC SMART WAIT FOR SAFETY ---
            print("Page load hone ka wait kiya ja raha hai...")
            try:
                # Dynamic Wait: Max 12 seconds wait karega page elements render hone ke liye
                WebDriverWait(driver, 12).until(
                    EC.presence_of_element_located((By.TAG_NAME, "h1"))
                )
                time.sleep(2.5)  # Safe buffer details fully populate hone ke liye (No manual ENTER needed!)
            except Exception:
                print("⚠️ Warning: Page load hone me thoda extra time lag raha hai...")
                time.sleep(3)
            
            # Base schema initialization
            company_data = {
                "URL": url,
                "Company Name": "N/A",
                "Business Website": "N/A",
                "Phone No.": "N/A",
                "Email": "N/A"
            }
            
            # 1. FETCH COMPANY NAME
            try:
                company_name_el = driver.find_element(By.XPATH, "//h1")
                company_data["Company Name"] = company_name_el.text.strip()
            except Exception:
                pass
            
            # 2. ITERATE OVER DYNAMIC DETAILS GRID
            try:
                info_items = driver.find_elements(By.CLASS_NAME, "information__item")
                for item in info_items:
                    try:
                        label_el = item.find_element(By.CLASS_NAME, "information__item-label")
                        value_el = item.find_element(By.CLASS_NAME, "information__item-value")
                        
                        label_txt = label_el.text.strip().lower()
                        
                        if "official resources" in label_txt:
                            try:
                                # First check for social icons/links inside social-media-list
                                social_links = value_el.find_elements(By.TAG_NAME, "a")
                                if social_links:
                                    extracted_urls = [link.get_attribute("href") for link in social_links if link.get_attribute("href")]
                                    company_data["Business Website"] = ", ".join(extracted_urls)
                                else:
                                    company_data["Business Website"] = value_el.text.strip()
                            except Exception:
                                company_data["Business Website"] = value_el.text.strip()
                                
                        elif "phone" in label_txt or "mobile" in label_txt:
                            company_data["Phone No."] = value_el.text.strip()
                            
                        elif "email" in label_txt:
                            company_data["Email"] = value_el.text.strip()
                            
                        else:
                            clean_col_name = label_txt.replace(":", "").strip().title()
                            if clean_col_name:
                                company_data[clean_col_name] = value_el.text.strip()
                                
                    except Exception:
                        continue
            except Exception:
                pass

            print(f"-> Extracted Data for: {company_data['Company Name']}")
            print(f"   Website/Socials: {company_data['Business Website']}")
            
            all_company_data.append(company_data)
            
        # 3. Save clean data to final master CSV
        if all_company_data:
            final_df = pd.DataFrame(all_company_data)
            final_df.to_csv("globy_final_dataset.csv", index=False)
            
            print("\n" + "🎉"*10)
            print("MUBARAK HO! Final dataset 'globy_final_dataset.csv' mein successfully save ho gaya hai.")
            print("🎉"*10)
        else:
            print("\n⚠️ Alert: Koi data extract nahi ho paya.")

    except Exception as e:
        print(f"\n[Error during scraping]: {e}")
        
    finally:
        # Windows handle issues fix: Safely try quitting, catch/ignore standard OS errors during garbage collection
        try:
            driver.close()
            driver.quit()
        except Exception:
            pass

if __name__ == "__main__":
     scrape_all_companies()


