# Airport Intelligence

An interactive full-stack aviation analytics platform combining **machine learning hub classification**, **interactive global network visualizations**, and a **tool-augmented Gemini AI

---

## Features

* **Predict:** Classifies airports into five tiers (`Unconnected`, `Feeder`, `Regional`, `Major`, `Global hub`) using a trained scikit-learn model (`model.joblib`) on 9 geographic and economic features.
* **Analysis:** Displays global key metrics and four interactive Plotly charts (Hub Class Distribution, World Network Map, GDP vs. Connectivity, and Continent Isolation).
* **Agent:** Powered by Google Gemini with custom Python tools (`search_airports`, `compare_airports`, `country_stats`) to query `airports_clean.csv` live.

---

## Tech Stack

* **Backend:** Python, FastAPI, Uvicorn, Jinja2
* **Frontend:** HTML5, Tailwind CSS, Plotly.js
* **ML & Data:** Scikit-Learn, Pandas, Joblib
* **AI:** Google GenAI SDK (`gemini-3.5-flash-lite`)

---

## Project Structure

```text
app.py                 # FastAPI app & Gemini agent
train.py               # ML training script
config.py              # Feature schema
charts.py              # Plotly chart builders
tools.py               # Gemini tool functions
airports_clean.csv     # Dataset
model.joblib           # Trained model
requirements.txt       # Dependencies
templates/index.html   # Tailwind UI
```

---

## Getting Started

```bash
git clone https://github.com/mclahrech-commits/skyroute-mcp-data-analysis.git
cd skyroute-mcp-data-analysis
pip install -r requirements.txt
uvicorn app:app --reload
```

Create a `.env` file with `GEMINI_API_KEY=your_key` before running the agent.
