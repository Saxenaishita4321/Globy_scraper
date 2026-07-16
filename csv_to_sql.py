import os
import urllib.parse
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv

load_dotenv()

def upload_csv_to_mysql():
    csv_filename = "globy_final_dataset.csv"
    
    if not os.path.exists(csv_filename):
        print(f"❌ Error: '{csv_filename}' file nahi mili!")
        return
    
    print(f"Reading data from '{csv_filename}'...")
    df = pd.read_csv(csv_filename)
    
    db_user = os.getenv("DB_USER", "root")
    db_password = os.getenv("DB_PASSWORD")
    db_host = os.getenv("DB_HOST", "127.0.0.1")
    db_port = os.getenv("DB_PORT", "3306")
    database_name = os.getenv("DB_NAME")
    
    if not db_password or not database_name:
        print("❌ Error: .env file me DB_PASSWORD ya DB_NAME missing hai!")
        return

    safe_password = urllib.parse.quote_plus(db_password)
    connection_string = f"mysql+pymysql://{db_user}:{safe_password}@{db_host}:{db_port}/{database_name}"
    
    try:
        print(f"Connecting to MySQL Database '{database_name}'...")
        engine = create_engine(connection_string)
        
        # if_exists='append' lagaya hai taaki purana data safe rahe
        df.to_sql(name='companies_info', con=engine, if_exists='append', index=False)
        print("🎉 SUCCESS: Data MySQL table me upload ho gaya!")
        
    except Exception as e:
        print(f"❌ Error uploading to MySQL: {e}")

if __name__ == "__main__":
    upload_csv_to_mysql()