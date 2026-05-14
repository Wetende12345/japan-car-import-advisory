import pandas as pd
from sqlalchemy import create_engine

def get_engine():
    DB_USER = "japan_user"
    DB_PASSWORD = "Mamapipi1234#"
    DB_HOST = "localhost"
    DB_NAME = "japan_cars"
    DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}"
    return create_engine(DATABASE_URL)

def calculate_import_cost(purchase_usd, shipping_usd=3200, insurance_rate=0.015, 
                         exchange_rate=129.5, engine_cc=1500):
    """
    Calculate full landed cost of importing a car to Kenya (as of 2026)
    """
    # Step 1: CIF Value
    insurance_usd = purchase_usd * insurance_rate
    cif_usd = purchase_usd + shipping_usd + insurance_usd
    cif_ksh = cif_usd * exchange_rate
    
    # Step 2: Kenyan Import Taxes & Duties (simplified but realistic)
    import_duty = cif_ksh * 0.25          # 25% Import Duty
    excise_duty = cif_ksh * 0.20          # 20% Excise (varies by engine)
    vat = (cif_ksh + import_duty + excise_duty) * 0.16   # 16% VAT
    
    # Other fees
    idf = cif_ksh * 0.035                 # Import Declaration Fee 3.5%
    port_charges = 85000                  # Approx KSh
    clearing_fees = 45000
    registration_ntsa = 35000
    other = 25000
    
    total_taxes_fees = import_duty + excise_duty + vat + idf + port_charges + \
                      clearing_fees + registration_ntsa + other
    
    total_landed_ksh = cif_ksh + total_taxes_fees
    total_landed_usd = total_landed_ksh / exchange_rate
    
    return {
        'purchase_usd': round(purchase_usd, 2),
        'cif_usd': round(cif_usd, 2),
        'total_landed_ksh': round(total_landed_ksh),
        'total_landed_usd': round(total_landed_usd, 2),
        'breakdown': {
            'import_duty': round(import_duty),
            'excise_duty': round(excise_duty),
            'vat': round(vat),
            'other_fees': round(total_taxes_fees - import_duty - excise_duty - vat)
        }
    }

def estimate_for_car(car_title, purchase_usd=None):
    engine = get_engine()
    df = pd.read_sql("SELECT * FROM cleaned_cars LIMIT 100", engine)
    
    if purchase_usd is None:
        # Try to find the car
        car = df[df['title'].str.contains(car_title, case=False, na=False)]
        if len(car) > 0:
            purchase_usd = car['price_usd'].iloc[0]
            print(f"Found car: {car['title'].iloc[0]}")
        else:
            purchase_usd = 12000  # default
    
    result = calculate_import_cost(purchase_usd)
    
    print(f"\n Import Cost Estimate for: {car_title}")
    print(f"Purchase Price (Japan) : ${result['purchase_usd']:,}")
    print(f"Total Landed Cost (Kenya): KSh {result['total_landed_ksh']:,} "
          f"(${result['total_landed_usd']:,})")
    print("\nBreakdown:")
    for key, value in result['breakdown'].items():
        print(f"  - {key.replace('_', ' ').title()}: KSh {value:,}")
    
    return result

if __name__ == "__main__":
    # Test with sample cars
    estimate_for_car("SUBARU FORESTER")
    estimate_for_car("NISSAN ROOX")
