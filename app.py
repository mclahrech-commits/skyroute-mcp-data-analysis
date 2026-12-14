import os
from pathlib import Path
import joblib
import pandas as pd
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from dotenv import load_dotenv
from google import genai
from google.genai import types

from config import TARGET, NUMERIC, CATEGORICAL
from charts import load, class_chart, map_chart, wealth_chart, isolation_chart, ORDER
from tools import search_airports, compare_airports, country_stats

load_dotenv()

app = FastAPI(title="Airport Intelligence")
templates = Jinja2Templates(directory="templates")

SYSTEM_PROMPT = """You are an airports data assistant.
Always respond strictly in English, regardless of the user's question language.
Use clear English labels and place names (e.g., Algiers, Algeria; Hub Class; Airlines; Destinations; Outbound Routes).
Answer only from tool results; if the data is missing, say so.
'Unconnected' means no routes recorded in this dataset."""


def load_dataset():
    df = load()
    for col in CATEGORICAL:
        if col in df.columns:
            df[col] = df[col].fillna("Unknown").astype(str)
    return df


def load_trained_model():
    for path in ["model.joblib", "models/model.joblib"]:
        if Path(path).exists():
            return joblib.load(path), path
    return None, None


DF = load_dataset()
MODEL, MODEL_PATH = load_trained_model()
GENAI_CLIENT = genai.Client() if os.getenv("GEMINI_API_KEY") else None
CHAT_SESSION = None


def get_chat():
    global CHAT_SESSION
    if GENAI_CLIENT is None:
        return None
    if CHAT_SESSION is None:
        model_name = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
        config = types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            tools=[search_airports, compare_airports, country_stats],
        )
        CHAT_SESSION = GENAI_CLIENT.chats.create(model=model_name, config=config)
    return CHAT_SESSION


class PredictRequest(BaseModel):
    features: dict


class AgentRequest(BaseModel):
    message: str


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    cat_options = {
        col: sorted(DF[col].dropna().unique().tolist()) if col in DF.columns else ["Unknown"]
        for col in CATEGORICAL
    }
    defaults = {
        col: float(DF[col].median()) if col in DF.columns else 0.0
        for col in NUMERIC
    }
    defaults.setdefault("latitude", 36.6910)
    defaults.setdefault("longitude", 3.2154)
    defaults.setdefault("altitude_ft", 82.0)
    defaults.setdefault("country_population", 45606480.0)
    defaults.setdefault("country_gdp_per_capita_usd", 5360.0)
    defaults.setdefault("airports_in_country", 45.0)
    defaults.setdefault("name_word_count", 4.0)

    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "numeric": NUMERIC,
            "categorical": CATEGORICAL,
            "defaults": defaults,
            "cat_options": cat_options,
            "feature_count": len(NUMERIC) + len(CATEGORICAL),
            "model_label": Path(MODEL_PATH).name if MODEL_PATH else "Not trained yet",
        },
    )


@app.get("/api/analysis")
def api_analysis():
    charts_data = {
        "class_chart": class_chart(DF).to_json(),
        "map_chart": map_chart(DF).to_json(),
        "wealth_chart": wealth_chart(DF).to_json(),
        "isolation_chart": isolation_chart(DF).to_json(),
    }
    summary = {
        "airports": int(len(DF)),
        "countries": int(DF["country"].nunique()) if "country" in DF.columns else 0,
        "routes": int(DF["n_routes_out"].sum()) if "n_routes_out" in DF.columns else 0,
        "classes": int(DF[TARGET].nunique()) if TARGET in DF.columns else 5,
    }
    return {"summary": summary, "charts": charts_data}


@app.post("/api/predict")
def api_predict(req: PredictRequest):
    if MODEL is None:
        return JSONResponse(
            status_code=400,
            content={"error": "Model file not found. Run `python .\\train.py` first."},
        )
    row = pd.DataFrame([req.features])[NUMERIC + CATEGORICAL]
    pred = str(MODEL.predict(row)[0])
    probs = []
    if hasattr(MODEL, "predict_proba"):
        raw_probs = MODEL.predict_proba(row)[0]
        classes = list(MODEL.classes_)
        pairs = [{"hub_class": str(c), "probability": float(p) * 100.0} for c, p in zip(classes, raw_probs)]
        pairs.sort(key=lambda x: ORDER.index(x["hub_class"]) if x["hub_class"] in ORDER else 99)
        probs = pairs
    return {"prediction": pred, "probabilities": probs, "model_path": MODEL_PATH}


@app.post("/api/agent")
def api_agent(req: AgentRequest):
    chat = get_chat()
    if chat is None:
        return JSONResponse(
            status_code=400,
            content={"error": "GEMINI_API_KEY is missing in .env"},
        )
    try:
        resp = chat.send_message(req.message)
        return {"reply": resp.text or "No response returned."}
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})
