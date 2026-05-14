import pandas as pd
import numpy as np
from sqlalchemy import create_engine
import re

def get_engine():
    DB_USER = "japan_user"
    DB_PASSWORD = "Mamapipi1234#"
    DB_HOST = "localhost"
    DB_NAME = "japan_cars"
    DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}"
    return create_engine(DATABASE_URL)

def clean_data():
    engine = get_engine()
    
    # Load raw data
    df = pd.read_sql("SELECT * FROM raw_beforward", engine)
    print(f"Original shape: {df.shape}")
    
    # 1. Basic cleaning
    df = df.copy()
    
    # Convert year to integer
    df['year'] = pd.to_numeric(df['year'], errors='coerce')
    df = df[df['year'] >= 2018]
    
    # Clean price
    df['price_usd'] = pd.to_numeric(df['price_usd'], errors='coerce')
    
    # Extract Make and Model from title
    def extract_make_model(title):
        if not isinstance(title, str):
            return pd.Series([None, None])
        parts = title.strip().split()
        make = parts[0] if parts else None
        model = " ".join(parts[1:]) if len(parts) > 1 else None
        return pd.Series([make, model])
    
    df[['make', 'model']] = df['title'].apply(extract_make_model)
    
    # Clean mileage
    def extract_mileage(mileage_str):
        if not isinstance(mileage_str, str):
            return None
        numbers = re.findall(r'\d+', mileage_str.replace(',', ''))
        return int(numbers[0]) if numbers else None
    
    df['mileage_km'] = df['mileage'].apply(extract_mileage)
    
    # Clean engine_cc
    def extract_engine(engine_str):
        if not isinstance(engine_str, str):
            return None
        numbers = re.findall(r'\d+', engine_str)
        return int(numbers[0]) if numbers else None
    
    df['engine_cc'] = df['engine_cc'].apply(extract_engine)
    
    # Standardize categorical columns
    df['fuel_type'] = df['fuel_type'].str.lower().str.strip()
    df['transmission'] = df['transmission'].str.upper().str.strip()
    df['body_type'] = df['body_type'].str.lower().str.strip()
    
    # Drop rows with critical missing values
    critical_cols = ['make', 'model', 'year', 'price_usd']
    df = df.dropna(subset=critical_cols)
    
    # Save cleaned data
    df.to_sql('cleaned_cars', engine, if_exists='replace', index=False)
    
    print(f" Cleaned data saved. New shape: {df.shape}")
    print("\nColumns:", df.columns.tolist())
    print("\nSample cleaned data:")
    print(df[['make', 'model', 'year', 'price_usd', 'mileage_km', 'engine_cc']].head())
    
    return df

if __name__ == "__main__":
    clean_data()
