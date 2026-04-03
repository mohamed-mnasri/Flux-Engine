INSERT INTO energy_grid (country_code, carbon_intensity_g, electricity_price_usd)
VALUES 
    ('TN', 450.0, 0.08),
    ('UK', 150.0, 0.35)
ON CONFLICT (country_code) DO NOTHING;

INSERT INTO fuel_market (country_code, diesel_price_usd, petrol_price_usd)
VALUES 
    ('TN', 0.70, 0.85),
    ('UK', 1.85, 1.95)
ON CONFLICT (country_code) DO NOTHING;

INSERT INTO vehicle_specs (model_name, engine_type, consumption_per_100km)
VALUES 
    ('Ford Transit Custom', 'ICE', 8.5),
    ('Tesla Model 3', 'EV', 15.0)
ON CONFLICT (model_name) DO NOTHING;