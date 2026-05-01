from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional
from agents.agent import run_agent

app = FastAPI(
    title="AUTOSAR AI Assistant",
    description="RAG + Agent system for AUTOSAR automotive software development across multiple chipsets.",
    version="2.0.0",
)

class Query(BaseModel):
    query: str
    chipset: Optional[str] = None  # aurix | s32k | rh850 | spc58 | tms570

class HealthResponse(BaseModel):
    status: str
    supported_chipsets: list

@app.get("/", response_model=HealthResponse)
def root():
    return {
        "status": "AUTOSAR AI Assistant running",
        "supported_chipsets": ["aurix", "s32k", "rh850", "spc58", "tms570"],
    }

@app.post("/ask")
def ask(request: Query):
    return run_agent(request.query, chipset=request.chipset)
