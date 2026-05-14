import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
import joblib

# Page config
st.set_page_config(page_title="Japan Car Import Advisor - Kenya", layout="wide")
st.title(" Japan Car Import Advisory Platform (Kenya)")
st.markdown("### Compare importing from Japan vs buying locally")

def get_engine():
    DB_USER = "japan_user"
    DB_PASSWORD = "Mamapipi1234#"
    DB_HOST = "localhost"
    DB_NAME = "japan_cars"
    return create_engine(f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}")

# Load data
engine = get_engine()
df = pd.read_sql("SELECT * FROM cleaned_cars", engine)

# Sidebar
st.sidebar.header("Navigation")
page = st.sidebar.selectbox("Choose Section", 
    [" Home", " Browse Japan Cars", " Import Cost Calculator", " Price Predictor", " Savings Comparison"])

# ================== HOME ==================
if page == " Home":
    st.header("Welcome to Kenya's Smart Car Import Advisor")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Cars Scraped", len(df))
    with col2:
        st.metric("Popular Makes", df['make'].nunique())
    with col3:
        st.metric("Avg Price (USD)", f"${df['price_usd'].mean():,.0f}")
    
    st.info("This tool helps you make informed decisions when importing cars from Japan.")

# ================== BROWSE CARS ==================
elif page == " Browse Japan Cars":
    st.header("Available Cars in Japan")
    search = st.text_input("Search by make or model")
    filtered = df
    if search:
        filtered = df[df['title'].str.contains(search, case=False)]
    st.dataframe(filtered[['title', 'year', 'price_usd', 'mileage_km', 'fuel_type']], use_container_width=True)

# ================== IMPORT CALCULATOR ==================
elif page == " Import Cost Calculator":
    st.header("Import Cost Estimator")
    selected_car = st.selectbox("Select a car", df['title'].unique())
    car_data = df[df['title'] == selected_car].iloc[0]
    
    purchase = st.number_input("Purchase Price (USD)", value=float(car_data['price_usd']))
    
    if st.button("Calculate Import Cost"):
        from scripts.import_calculator import calculate_import_cost
        result = calculate_import_cost(purchase)
        
        st.success(f"**Total Landed Cost: KSh {result['total_landed_ksh']:,}**")
        st.json(result)

# ================== ML PREDICTOR ==================
elif page == " Price Predictor":
    st.header("AI Japan Price Predictor")
    col1, col2 = st.columns(2)
    with col1:
        make = st.text_input("Make", "TOYOTA")
        model_name = st.text_input("Model", "COROLLA")
        year = st.number_input("Year", 2018, 2026, 2023)
    with col2:
        mileage = st.number_input("Mileage (km)", 0, 200000, 50000)
        engine = st.number_input("Engine CC", 1000, 5000, 1500)
        fuel = st.selectbox("Fuel Type", ["petrol", "diesel", "hybrid"])
    
    if st.button("Predict Fair Price in Japan"):
        from scripts.ml_price_predictor import predict_price
        pred = predict_price(make.upper(), model_name, year, mileage, engine, fuel)
        st.success(f"**Predicted Price: ${pred:,}**")

# ================== SAVINGS COMPARISON ==================
elif page == " Savings Comparison":
    st.header("Import vs Local Market Savings")
    st.info("This section can be expanded later with local Kenyan prices from Cheki.co.ke")

# Run the app
if __name__ == "__main__":
    st.sidebar.success("Project Complete!")
