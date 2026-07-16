import time
import pandas as pd
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By

# 1. Browser start karna
driver = uc.Chrome()
driver.get("https://globy.com") # Globy ka exact URL

# 2. Cloudflare pass hone ke liye human delay dena
print("Waiting for Cloudflare to clear...")
time.sleep(10) 

# 3. Data Scrape karne ka loop
scraped_data = []

# Maan lijiye hume products ka data chahiye (ye sample selectors hain)
products = driver.find_elements(By.CLASS_NAME, "product-card") # Globy ke actual class se replace karein

for product in products:
    try:
        title = product.find_element(By.CLASS_NAME, "product-title").text
        price = product.find_element(By.CLASS_NAME, "product-price").text
        
        scraped_data.append({
            "Title": title,
            "Price": price
        })
    except Exception as e:
        continue

# 4. Data ko Pandas DataFrame mein convert karke CSV banana
df = pd.DataFrame(scraped_data)
df.to_csv("globy_data.csv", index=False)
print("Data successfully saved in globy_data.csv!")

driver.quit()