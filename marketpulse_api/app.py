from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from contextlib import asynccontextmanager
from business_engine import run_marketpulse_engine
from fastapi.concurrency import run_in_threadpool  # <-- Critical for blocking ML code
import joblib
import uvicorn
import os


# GLOBAL OBJECTS

ml_models = {
    "forecast_model": None,
    "product_mapping": None
}

# LOAD MODEL & PRODUCT MAPPING

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        model_path = "models/model.pkl"
        mapping_path = "product_mapping.pkl"

        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model not found: {model_path}")

        if not os.path.exists(mapping_path):
            raise FileNotFoundError(f"Product mapping not found: {mapping_path}")

        ml_models["forecast_model"] = joblib.load(model_path)
        ml_models["product_mapping"] = joblib.load(mapping_path)

        print("=" * 60)
        print(" MarketPulse API Started Successfully")
        print(" Forecast model loaded")
        print(" Product mapping loaded")
        print("=" * 60)
    except Exception as e:
        print(f"Startup Error: {e}")
    yield
    ml_models.clear()
    print("=" * 60)
    print(" MarketPulse API Stopped")
    print("=" * 60)

# IMPORT SCHEMAS

from models import (
    ForecastRequest,
    ForecastResponse,
    InventoryRequest,
    InventoryResponse,
    PricingRequest,
    PricingResponse,
    LogisticsRequest,
    LogisticsResponse,
    ParityRequest,
    ParityResponse,
    MarketPulseRequest
)

# IMPORT BUSINESS LOGICs

from forecast import demand_forecast
from inventory import optimize_inventory
from pricing import dynamic_pricing
from logistics import optimize_logistics
from parity import monitor_parity

# Create FASTAPI APP

app = FastAPI(
    title="MarketPulse Intelligence API",
    description="AI-powered business intelligence platform.",
    version="2.0.0",
    lifespan=lifespan
)

@app.get("/")
async def root():
    return {
        "message": "Welcome to MarketPulse Intelligence API",
        "version": "2.0.0",
        "status": "Running"
    }

# NEW REAL-TIME WEBSOCKET ENDPOINT 

@app.websocket("/ws/marketpulse")
async def marketpulse_websocket_endpoint(websocket: WebSocket):
    """
    Handles real-time stream request pipelines for MarketPulse intelligence.
    Receives JSON matching MarketPulseRequest schema, runs inference in a threadpool,
    and returns real-time responses over the persistent connection.
    """
    await websocket.accept()
    try:
        while True:
            
            # Receive JSON payload from client
            
            data = await websocket.receive_json()
            
            
            # Validate payload using your existing Pydantic schema
            
            try:
                request_payload = MarketPulseRequest(**data)
            except Exception as validation_error:
                await websocket.send_json({"error": f"Validation Error: {str(validation_error)}"})
                continue

            
            # CRITICAL: Offload joblib/ML execution to a worker thread to prevent freezing the server
            
            engine_result = await run_in_threadpool(
                run_marketpulse_engine,
                request_payload.forecast,
                request_payload.logistics,
                ml_models["forecast_model"],
                ml_models["product_mapping"]
            )
            
            
            # Stream the evaluation result back instantly
            
            await websocket.send_json({"status": "success", "data": engine_result})
            
    except WebSocketDisconnect:
        print("MarketPulse WebSocket disconnected cleanly by the client.")
    except Exception as e:
        print(f"WebSocket Error: {e}")
        try:
            await websocket.send_json({"error": "Internal server processing error."})
        except:
            pass


#  RETAINED HTTP POST ENDPOINTS 

@app.post("/forecast", response_model=ForecastResponse)
async def forecast_endpoint(request: ForecastRequest):
    try:
        return demand_forecast(request, ml_models["forecast_model"], ml_models["product_mapping"])
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/inventory", response_model=InventoryResponse)
async def inventory_endpoint(request: InventoryRequest):
    try:
        return optimize_inventory(request)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/pricing", response_model=PricingResponse)
async def pricing_endpoint(request: PricingRequest):
    try:
        return dynamic_pricing(request)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/logistics", response_model=LogisticsResponse)
async def logistics_endpoint(request: LogisticsRequest):
    try:
        return optimize_logistics(request)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/parity", response_model=ParityResponse)
async def parity_endpoint(request: ParityRequest):
    try:
        return monitor_parity(request)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/marketpulse/intelligence")
async def intelligence(request: MarketPulseRequest):
    return run_marketpulse_engine(
        request.forecast,
        request.logistics,
        ml_models["forecast_model"],
        ml_models["product_mapping"]
    )

if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
