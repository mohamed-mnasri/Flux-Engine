# ⚡ Flux-Engine
**AI-Driven Fleet & Energy Intelligence Platform**

Flux-Engine is a serverless, AI-powered enterprise backend designed to audit and optimize logistics fleets. By cross-referencing real-time regional carbon grid intensities with local fuel markets, it calculates the exact financial and environmental impact of transitioning Internal Combustion Engine (ICE) fleets to Electric Vehicles (EV). 

It features an automated ETL pipeline, a bulk-processing engine for enterprise CSV uploads, and integrates **Google Gemini 2.5 Flash** to generate dynamic, COO-ready strategy reports.

## 🚀 Tech Stack
* **Backend:** Python, FastAPI, Uvicorn
* **Database:** PostgreSQL (Hosted serverless on AWS via Neon.tech)
* **AI Engine:** Google Gemini (GenAI SDK)
* **Data Pipelines:** Python `requests`, `psycopg2`
* **Frontend MVP:** HTML, Tailwind CSS, Chart.js

## 🧠 System Architecture

1. **The ETL Pipeline (`etl_pipeline.py`):** Automatically fetches live, open-source carbon intensity data (e.g., UK National Grid API) and upserts it into the cloud database.
2. **The Tiered Data Strategy:** Utilizes a fallback benchmark system in PostgreSQL for regions without open real-time APIs, ensuring uninterrupted global functionality.
3. **The Core Engine (`main.py`):** Processes single-vehicle queries or 50+ vehicle bulk enterprise CSV uploads, executing localized financial and environmental math.
4. **The AI Consultant:** Injects the final mathematical outputs into a dynamic prompt for Gemini 2.5 Flash, generating a contextual, human-readable executive summary.

## ⚙️ Features
* **Interactive Dashboard:** A lightweight frontend to visualize route costs and AI summaries in real-time.
* **B2B Fleet Optimization:** A dedicated `/api/v1/optimize-fleet` endpoint accepting `multipart/form-data` CSV uploads to process entire company fleets asynchronously.
* **Zero-Cost Infrastructure:** Built entirely on free-tier, production-ready cloud services (Neon, Google AI Studio).

## 🛠️ Local Setup & Installation

**1. Clone the repository and install dependencies**
```bash
git clone [https://github.com/yourusername/Flux-Engine.git](https://github.com/yourusername/Flux-Engine.git)
cd Flux-Engine/backend
pip install -r requirements.txt