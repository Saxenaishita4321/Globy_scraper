# 🚀 Automated End-to-End B2B Data Scraping Pipeline

An automated data engineering pipeline built using Python, Selenium (`undetected-chromedriver`), and SQLAlchemy. The pipeline dynamically extracts product/company links, scrapes targeted B2B contact details, handles anti-bot detection (Cloudflare), and streams the clean structured dataset directly into a local MySQL database.

---

## 🛠️ Architecture Overview

The pipeline operates in three interconnected stages, triggered by a single controller file:
1. **Link Extractor (`scraper.py`):** Opens the listing directory, scrolls dynamically to discover products, and extracts unique product and company URLs.
2. **Deep Web Scraper (`final_scraper.py`):** Iterates over collected URLs using dynamic waiting mechanisms (`WebDriverWait`) to grab company names, phone numbers, websites, and emails.
3. **Database Loader (`csv_to_sql.py`):** Parses the generated dataset, handles character/credential encoding securely via dynamic masking, and loads the data smoothly into a designated MySQL database.

---

## ⚙️ Tech Stack & Prerequisites

Make sure you have Python installed, then install the required dependencies using the command below:

```bash
pip install undetected-chromedriver pandas sqlalchemy pymysql python-dotenv