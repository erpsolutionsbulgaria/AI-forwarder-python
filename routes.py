import os
from fastapi import FastAPI, APIRouter, Depends, Header, HTTPException
from typing import List
from pydantic import BaseModel, Field
from ai_call import construct_positions
from schemas import FileRequest
from typing import Optional

# # Create the FastAPI app
# app = FastAPI(
#     title="My Sample API",
#     description="A simple API example with a POST endpoint",
#     version="1.0.0",
# )

router = APIRouter()
API_KEY = os.getenv("X_API_KEY")

def require_api_key(x_api_key: Optional[str] = Header(None)):
    if not API_KEY or x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")

# Define the POST endpoint
@router.post("/generate", dependencies=[Depends(require_api_key)])
async def process_files(files: FileRequest):
    """
    Receives user data as JSON and returns a confirmation message.
    """
    try:
        print(files)
        await construct_positions(files)
        # Here you could save to a database, etc.
        return {
        }
    except Exception as e:
        # Optional: add logging here
        raise HTTPException(status_code=500, detail=f"Processing failed: {e}")

