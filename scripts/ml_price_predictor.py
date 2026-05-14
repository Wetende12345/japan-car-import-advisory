import pandas as pd
import numpy as np
from sqlalchemy import create_engine
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
import joblib
import warnings
warnings.filterwarnings('ignore')

def get_engine():
    DB_USER = "japan_user"
    DB_PASSWORD = "Mamapipi1234#"
    DB_HOST = "localhost"
    DB_NAME = "japan_cars"
    DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}"
    return create_engine(DATABASE_URL)

def train_price_model():
    engine = get_engine()
    df = pd.read_sql("SELECT * FROM cleaned_cars", engine)
    
    print(f"Training on {len(df)} car records...")
    
    # Feature Engineering
    df = df.copy()
    df['age'] = 2026 - df['year']
    df['mileage_km'] = pd.to_numeric(df['mileage_km'], errors='coerce')
    df['engine_cc'] = pd.to_numeric(df['engine_cc'], errors='coerce')
    
    # Select features
    features = ['year', 'age', 'mileage_km', 'engine_cc', 'make', 'fuel_type', 'transmission']
    target = 'price_usd'
    
    X = df[features].copy()
    y = df[target]
    
    # Handle categorical variables
    X = pd.get_dummies(X, columns=['make', 'fuel_type', 'transmission'], drop_first=True)
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Train model
    model = RandomForestRegressor(n_estimators=200, random_state=42)
    model.fit(X_train, y_train)
    
    # Evaluate
    predictions = model.predict(X_test)
    mae = mean_absolute_error(y_test, predictions)
    r2 = r2_score(y_test, predictions)
    
    print(f"✅ Model Training Completed!")
    print(f"Mean Absolute Error: ${mae:,.2f}")
    print(f"R² Score: {r2:.4f}")
    
    # Save model
    joblib.dump(model, 'models/price_predictor.joblib')
    joblib.dump(X.columns.tolist(), 'models/feature_names.joblib')
    
    print("Model and feature names saved successfully!")
    return model

def predict_price(make, model_name, year, mileage_km=50000, engine_cc=1500, 
                 fuel_type='petrol', transmission='AT'):
    """Predict price for a new car"""
    model = joblib.load('models/price_predictor.joblib')
    feature_names = joblib.load('models/feature_names.joblib')
    
    input_data = pd.DataFrame([{
        'year': year,
        'age': 2026 - year,
        'mileage_km': mileage_km,
        'engine_cc': engine_cc,
        'make': make,
        'fuel_type': fuel_type,
        'transmission': transmission
    }])
    
    input_encoded = pd.get_dummies(input_data, columns=['make', 'fuel_type', 'transmission'])
    input_encoded = input_encoded.reindex(columns=feature_names, fill_value=0)
    
    predicted_price = model.predict(input_encoded)[0]
    return round(predicted_price, 2)

if __name__ == "__main__":
    # Train the model
    train_price_model()
    
    # Test predictions
    print("\n🔮 Sample Predictions:")
    print("Subaru Forester 2023:", predict_price("SUBARU", "FORESTER", 2023, 60000))
    print("Nissan Roox 2021:", predict_price("NISSAN", "ROOX", 2021, 48000))
