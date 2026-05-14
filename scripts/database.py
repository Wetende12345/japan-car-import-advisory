from sqlalchemy import create_engine
import pandas as pd

def get_engine():
    DB_USER = "japan_user"
    DB_PASSWORD = "Mamapipi1234#"
    DB_HOST = "localhost"
    DB_NAME = "japan_cars"
    
    DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}"
    engine = create_engine(DATABASE_URL)
    return engine

def load_data_to_db(csv_path="data/raw/beforward_combined.csv", table_name="raw_beforward"):
    engine = get_engine()
    
    df = pd.read_csv(csv_path)
    df.to_sql(table_name, engine, if_exists='replace', index=False)
    
    print(f"✅ Successfully loaded {len(df)} car records into table '{table_name}'")
    
    # Verify
    count = pd.read_sql(f"SELECT COUNT(*) FROM {table_name}", engine).iloc[0,0]
    print(f"Total rows in database: {count}")
    
    print("\nSample data:")
    print(pd.read_sql(f"SELECT * FROM {table_name} LIMIT 5", engine))

if __name__ == "__main__":
    load_data_to_db()
