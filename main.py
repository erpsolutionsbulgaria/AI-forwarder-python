# main.py
import os
from fastapi import FastAPI, Header, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from routes import router  # or from app_routes import router

API_KEY = os.getenv("API_KEY")  # set this in your env

app = FastAPI()

# CORS – allow your n8n URL (or "*" during dev)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://ritobis.app.n8n.cloud", "http://localhost:5678", "*"],  # narrow in prod
    allow_methods=["*"],
    allow_headers=["*"],
)

def require_api_key(x_api_key: str = Header(None)):
    if not API_KEY or x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")

app.include_router(router)
