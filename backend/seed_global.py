import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.getenv("DATABASE_URL")

# Realistic Benchmark Data 
# (Carbon gCO2/kWh, Elec Price USD, Diesel Price USD, Petrol Price USD)
global_regions = [
    ('FR', 60.0, 0.28, 1.95, 2.05),   # France (Heavy Nuclear)
    ('DE', 350.0, 0.40, 1.85, 1.95),  # Germany
    ('US', 380.0, 0.17, 1.05, 0.95),  # USA Average
    ('ME', 550.0, 0.05, 0.60, 0.65),  # Middle East Avg
    ('AFR', 600.0, 0.12, 1.00, 1.10), # Africa Avg
    ('APAC', 480.0, 0.15, 1.10, 1.20),# Asia-Pacific (Heavy manufacturing, coal mix)
    ('LATAM', 250.0, 0.12, 1.00, 1.05)# Latin America (High hydro-electric power)
]

def seed_global_data():
    print("🌍 Injecting Global Benchmarks into Neon DB...")
    try:
        conn = psycopg2.connect(db_url)
        cursor = conn.cursor()
        
        for region in global_regions:
            code, carbon, elec, diesel, petrol = region
            
            # Upsert Energy Grid
            cursor.execute("""
                INSERT INTO energy_grid (country_code, carbon_intensity_g, electricity_price_usd)
                VALUES (%s, %s, %s)
                ON CONFLICT (country_code) 
                DO UPDATE SET carbon_intensity_g = EXCLUDED.carbon_intensity_g, 
                              electricity_price_usd = EXCLUDED.electricity_price_usd;
            """, (code, carbon, elec))
            
            # Upsert Fuel Market
            cursor.execute("""
                INSERT INTO fuel_market (country_code, diesel_price_usd, petrol_price_usd)
                VALUES (%s, %s, %s)
                ON CONFLICT (country_code) 
                DO UPDATE SET diesel_price_usd = EXCLUDED.diesel_price_usd, 
                              petrol_price_usd = EXCLUDED.petrol_price_usd;
            """, (code, diesel, petrol))
            
            print(f"✅ Loaded region: {code}")

        conn.commit()
        cursor.close()
        conn.close()
        print("\n🏁 Global Seeding Complete!")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    seed_global_data()