import csv
import random

# Realistic B2B Fleet Data - DIVERSE EDITION
regions = ['FR', 'UK', 'US', 'ME', 'TN']

# ICE (Internal Combustion Engine) Categories
ice_logistics = ['Ford Transit Custom', 'Mercedes Sprinter']
ice_standard = ['Toyota Corolla', 'Nissan Juke', 'Peugeot 208']
ice_executive = ['BMW M3', 'Mercedes-Benz E-Class']

# EV (Electric Vehicle) Categories
ev_logistics = ['Ford E-Transit', 'Rivian EDV']
ev_standard = ['Volkswagen ID.4', 'Nissan Leaf', 'Renault Zoe', 'Hyundai Ioniq 5']
ev_executive = ['Tesla Model 3', 'Porsche Taycan']

def generate_vehicle(vid):
    # 80% chance it's currently an ICE vehicle (since the goal is an EV transition audit)
    is_ice = random.random() > 0.20 
    
    # Determine the "Role" of the vehicle in the company
    # 50% Logistics, 40% Standard/Sales Reps, 10% Executive
    role_roll = random.random()
    
    if is_ice:
        if role_roll < 0.50:
            model = random.choice(ice_logistics)
        elif role_roll < 0.90:
            model = random.choice(ice_standard)
        else:
            model = random.choice(ice_executive)
    else:
        if role_roll < 0.50:
            model = random.choice(ev_logistics)
        elif role_roll < 0.90:
            model = random.choice(ev_standard)
        else:
            model = random.choice(ev_executive)

    # Assign regions (Heavily weighted towards Europe/US for this fictional company)
    region = random.choices(regions, weights=[40, 30, 15, 10, 5])[0]
    
    # Assign daily kilometers based on their Role
    if role_roll < 0.50: 
        # Vans drive the most
        daily_km = round(random.uniform(150.0, 450.0), 1)
    elif role_roll < 0.90: 
        # Sales reps drive an average amount
        daily_km = round(random.uniform(50.0, 200.0), 1)
    else: 
        # Executives drive less (mostly city commuting)
        daily_km = round(random.uniform(20.0, 80.0), 1)

    return {
        'vehicle_id': f"FLT-{str(vid).zfill(4)}",
        'vehicle_model': model,
        'engine_type': 'ICE' if is_ice else 'EV',
        'region': region,
        'daily_km': daily_km
    }

print("🏭 Generating DIVERSE B2B Fleet Data...")
fleet_data = [generate_vehicle(i) for i in range(1, 51)]

# Save to CSV
csv_filename = 'sample_fleet.csv'
with open(csv_filename, mode='w', newline='', encoding='utf-8') as file:
    writer = csv.DictWriter(file, fieldnames=['vehicle_id', 'vehicle_model', 'engine_type', 'region', 'daily_km'])
    writer.writeheader()
    writer.writerows(fleet_data)

print(f"✅ Successfully created {csv_filename} with 50 highly diverse vehicles!")