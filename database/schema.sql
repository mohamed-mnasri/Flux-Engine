CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE TABLE IF NOT EXISTS energy_grid (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    country_code VARCHAR(5) UNIQUE NOT NULL,    
    carbon_intensity_g DECIMAL,                 
    electricity_price_usd DECIMAL,              
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS fuel_market (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    country_code VARCHAR(5) UNIQUE NOT NULL,
    diesel_price_usd DECIMAL,
    petrol_price_usd DECIMAL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS vehicle_specs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    model_name TEXT UNIQUE NOT NULL,
    engine_type VARCHAR(10) CHECK (engine_type IN ('EV', 'ICE')),
    consumption_per_100km DECIMAL               
);