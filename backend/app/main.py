# ==========================================
# FLUX-ENGINE CORE API
# ==========================================
import os
import csv
import io
import psycopg2
from psycopg2.extras import RealDictCursor
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import HTMLResponse
from dotenv import load_dotenv
from google import genai

# --- 1. Environment & Config Setup ---
# Load environment variables (Database credentials & API Keys)
load_dotenv()
db_url = os.getenv("DATABASE_URL")
gemini_api_key = os.getenv("GEMINI_API_KEY")

# Initialize Google Gemini Client (Using 2.5 Flash for speed)
ai_client = genai.Client(api_key=gemini_api_key)

# Initialize FastAPI Application
app = FastAPI(
    title="Flux-Engine API",
    description="AI-Driven Fleet & Energy Intelligence Platform",
    version="1.0.0"
)

# --- 2. Database Helper Functions ---
def get_db_connection():
    """Establishes a connection to the Neon PostgreSQL database and returns rows as dictionaries."""
    return psycopg2.connect(db_url, cursor_factory=RealDictCursor)

# --- 3. AI Helper Functions ---
def generate_ai_insight(region, savings, ev_emissions, grid_intensity):
    """Generates a targeted AI summary for a single vehicle comparison."""
    prompt = f"""
    You are an AI Fleet Consultant. Analyze this data:
    - Region: {region}
    - Savings per 100km by switching to EV: ${savings} USD
    - EV Carbon Emissions per 100km: {ev_emissions} kg CO2
    - Grid Carbon Intensity: {grid_intensity} gCO2/kWh
    
    Write a 2-sentence executive summary for a fleet manager. 
    Mention if the financial savings are worth it and briefly comment on the environmental impact based on the grid intensity. 
    Keep it highly professional and data-driven. Do not use markdown formatting.
    """
    try:
        response = ai_client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )
        return response.text.strip()
    except Exception as e:
        return "AI Insight temporarily unavailable."

# --- 4. Core API Endpoints ---

@app.get("/", response_class=HTMLResponse)
def serve_dashboard():
    """Serves the interactive HTML frontend dashboard on the root URL."""
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <title>Flux-Engine Dashboard</title>
        <script src="https://cdn.tailwindcss.com"></script>
        <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    </head>
    <body class="bg-gray-900 text-white font-sans p-10">
        <div class="max-w-5xl mx-auto">
            <h1 class="text-4xl font-bold mb-2 text-emerald-400">⚡ Flux-Engine</h1>
            <p class="text-gray-400 mb-8">AI-Driven Fleet & Energy Intelligence Platform</p>
            
            <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
                <div class="bg-gray-800 p-6 rounded-lg shadow-lg border border-gray-700">
                    <h2 class="text-xl font-semibold mb-4 text-emerald-400">Run Analysis</h2>
                    <label class="block text-sm text-gray-400 mb-1">Region Code</label>
                    <select id="region" class="w-full bg-gray-700 rounded p-2 mb-4 text-white">
                        <option value="UK">United Kingdom (UK)</option>
                        <option value="FR">France (FR)</option>
                        <option value="DE">Germany (DE)</option>
                        <option value="US">United States (US)</option>
                        <option value="TN">Tunisia (TN)</option>
                        <option value="ME">Middle East (ME)</option>
                        <option value="AFR">Africa Avg (AFR)</option>
                        <option value="APAC">Asia-Pacific (APAC)</option>
                        <option value="LATAM">Latin America (LATAM)</option>
                    </select>
                    
                    <label class="block text-sm text-gray-400 mb-1">Distance (km)</label>
                    <input type="number" id="distance" value="150" class="w-full bg-gray-700 rounded p-2 mb-6 text-white">
                    
                    <button onclick="fetchData()" class="w-full bg-emerald-500 hover:bg-emerald-600 text-white font-bold py-2 px-4 rounded transition">
                        Analyze Fleet Route
                    </button>
                </div>
                
                <div class="bg-gray-800 p-6 rounded-lg shadow-lg border border-gray-700 md:col-span-2">
                    <h2 class="text-xl font-semibold mb-4 text-emerald-400">Financial Comparison (USD)</h2>
                    <canvas id="costChart" height="100"></canvas>
                </div>
            </div>

            <div class="mt-6 bg-gray-800 p-6 rounded-lg shadow-lg border border-gray-700 border-l-4 border-l-emerald-500">
                <h3 class="text-lg font-bold text-gray-300 mb-2">🤖 AI Executive Summary</h3>
                <p id="aiSummary" class="text-gray-400 italic">Run an analysis to generate an AI strategy report...</p>
            </div>
        </div>

        <script>
            let costChart;

            async function fetchData() {
                const region = document.getElementById('region').value;
                const distance = document.getElementById('distance').value;
                document.getElementById('aiSummary').innerText = "Analyzing live data...";

                const response = await fetch(`/api/v1/compare?country_code=${region}&distance_km=${distance}`);
                const data = await response.json();

                if(response.ok) {
                    document.getElementById('aiSummary').innerText = `"${data.ai_executive_summary}"`;
                    updateChart(data.financial_analysis.ice_cost_usd, data.financial_analysis.ev_cost_usd);
                } else {
                    document.getElementById('aiSummary').innerText = "Error: " + data.detail;
                }
            }

            function updateChart(iceCost, evCost) {
                const ctx = document.getElementById('costChart').getContext('2d');
                if (costChart) costChart.destroy();
                
                costChart = new Chart(ctx, {
                    type: 'bar',
                    data: {
                        labels: ['Diesel (ICE)', 'Electric (EV)'],
                        datasets: [{
                            label: 'Trip Cost ($)',
                            data: [iceCost, evCost],
                            backgroundColor: ['#ef4444', '#10b981'],
                            borderRadius: 6
                        }]
                    },
                    options: { scales: { y: { beginAtZero: true, grid: { color: '#374151' } } }, plugins: { legend: { display: false } } }
                });
            }
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@app.get("/api/v1/compare")
def compare_fleet(country_code: str = "TN", distance_km: float = 100.0):
    """Compares the financial and environmental cost of 1 ICE vs 1 EV in a specific region."""
    country_code = country_code.upper()
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT carbon_intensity_g, electricity_price_usd FROM energy_grid WHERE country_code = %s", (country_code,))
        energy = cursor.fetchone()
        
        cursor.execute("SELECT diesel_price_usd FROM fuel_market WHERE country_code = %s", (country_code,))
        fuel = cursor.fetchone()
        
        cursor.execute("SELECT model_name, consumption_per_100km FROM vehicle_specs WHERE engine_type = 'ICE' LIMIT 1")
        ice_vehicle = cursor.fetchone()
        
        cursor.execute("SELECT model_name, consumption_per_100km FROM vehicle_specs WHERE engine_type = 'EV' LIMIT 1")
        ev_vehicle = cursor.fetchone()
        
        cursor.close()
        conn.close()

        if not energy or not fuel:
            raise HTTPException(status_code=404, detail=f"Data for country '{country_code}' not found in database.")

        # Business Math Logic
        ice_cost = (distance_km / 100) * float(ice_vehicle['consumption_per_100km']) * float(fuel['diesel_price_usd'])
        ev_cost = (distance_km / 100) * float(ev_vehicle['consumption_per_100km']) * float(energy['electricity_price_usd'])
        ev_emissions_kg = ((distance_km / 100) * float(ev_vehicle['consumption_per_100km']) * float(energy['carbon_intensity_g'])) / 1000
        savings = round(ice_cost - ev_cost, 2)

        # Trigger Gemini AI
        ai_summary = generate_ai_insight(
            region=country_code, 
            savings=savings, 
            ev_emissions=round(ev_emissions_kg, 2), 
            grid_intensity=float(energy['carbon_intensity_g'])
        )

        return {
            "region": country_code,
            "distance_km": distance_km,
            "vehicles_compared": {
                "ice": ice_vehicle['model_name'],
                "ev": ev_vehicle['model_name']
            },
            "financial_analysis": {
                "ice_cost_usd": round(ice_cost, 2),
                "ev_cost_usd": round(ev_cost, 2),
                "potential_savings_usd": savings
            },
            "environmental_analysis": {
                "ev_carbon_emissions_kg": round(ev_emissions_kg, 2),
                "regional_grid_intensity_g": float(energy['carbon_intensity_g'])
            },
            "ai_executive_summary": ai_summary
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/optimize-fleet")
async def optimize_bulk_fleet(file: UploadFile = File(...)):
    """Accepts a CSV of fleet vehicles and returns a company-wide transition audit."""
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed.")

    try:
        # Read the uploaded CSV file
        contents = await file.read()
        decoded = contents.decode('utf-8')
        csv_reader = csv.DictReader(io.StringIO(decoded))
        
        fleet_data = list(csv_reader)
        
        if not fleet_data:
            raise HTTPException(status_code=400, detail="CSV file is empty.")

        conn = get_db_connection()
        cursor = conn.cursor()

        total_daily_distance = 0
        total_ice_cost = 0
        total_ev_cost = 0
        total_ev_emissions_kg = 0
        processed_vehicles = 0

        # Process each vehicle in the CSV
        for row in fleet_data:
            # Expected CSV Headers: vehicle_id, vehicle_model, engine_type, region, daily_km
            region = row.get('region', 'UK').upper()
            daily_km = float(row.get('daily_km', 100))
            
            # Fetch Region Data
            cursor.execute("SELECT carbon_intensity_g, electricity_price_usd FROM energy_grid WHERE country_code = %s", (region,))
            energy = cursor.fetchone()
            
            cursor.execute("SELECT diesel_price_usd FROM fuel_market WHERE country_code = %s", (region,))
            fuel = cursor.fetchone()
            
            # Fetch Benchmark Vehicles
            cursor.execute("SELECT consumption_per_100km FROM vehicle_specs WHERE engine_type = 'ICE' LIMIT 1")
            ice_vehicle = cursor.fetchone()
            
            cursor.execute("SELECT consumption_per_100km FROM vehicle_specs WHERE engine_type = 'EV' LIMIT 1")
            ev_vehicle = cursor.fetchone()

            if energy and fuel and ice_vehicle and ev_vehicle:
                # Math
                ice_cost = (daily_km / 100) * float(ice_vehicle['consumption_per_100km']) * float(fuel['diesel_price_usd'])
                ev_cost = (daily_km / 100) * float(ev_vehicle['consumption_per_100km']) * float(energy['electricity_price_usd'])
                ev_carbon = ((daily_km / 100) * float(ev_vehicle['consumption_per_100km']) * float(energy['carbon_intensity_g'])) / 1000
                
                # Add to fleet totals
                total_daily_distance += daily_km
                total_ice_cost += ice_cost
                total_ev_cost += ev_cost
                total_ev_emissions_kg += ev_carbon
                processed_vehicles += 1

        cursor.close()
        conn.close()

        fleet_savings_usd = round(total_ice_cost - total_ev_cost, 2)

        # Trigger Gemini for a Fleet-Wide Strategy Report
        prompt = f"""
        You are an Enterprise Fleet Consultant. A company just ran an audit on their fleet of {processed_vehicles} vehicles.
        - Total Daily Distance: {total_daily_distance} km
        - Total Fleet Savings if switched to EV: ${fleet_savings_usd} USD per day
        - New Total Fleet Carbon Emissions: {round(total_ev_emissions_kg, 2)} kg CO2 per day
        
        Write a professional, 3-sentence executive summary advising the Chief Operating Officer (COO) on whether they should proceed with transitioning their fleet to electric vehicles based on these daily savings. Do not use markdown.
        """
        try:
            ai_response = ai_client.models.generate_content(model='gemini-2.5-flash', contents=prompt)
            ai_summary = ai_response.text.strip()
        except:
            ai_summary = "AI analysis unavailable."

        return {
            "audit_status": "Success",
            "fleet_size_processed": processed_vehicles,
            "total_daily_distance_km": total_daily_distance,
            "fleet_financials_daily": {
                "current_ice_cost_usd": round(total_ice_cost, 2),
                "projected_ev_cost_usd": round(total_ev_cost, 2),
                "total_savings_usd": fleet_savings_usd
            },
            "fleet_environmental_daily": {
                "projected_ev_emissions_kg": round(total_ev_emissions_kg, 2)
            },
            "coo_executive_report": ai_summary
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))