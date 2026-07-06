from fastapi import FastAPI, HTTPException
from contextlib import asynccontextmanager
from business_engine import run_marketpulse_engine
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
    ParityResponse
)


# IMPORT BUSINESS LOGICs


from forecast import demand_forecast
from inventory import optimize_inventory
from pricing import dynamic_pricing
from logistics import optimize_logistics
from parity import monitor_parity
from models import MarketPulseRequest

# FASTAPI APP


app = FastAPI(
    title="MarketPulse Intelligence API",
    description="""
AI-powered business intelligence platform.

Features

• Demand Forecasting
• Inventory Optimization
• Dynamic Pricing
• Logistics Optimization
• Price Parity Monitoring
""",
    version="2.0.0",
    lifespan=lifespan
)


# HOME


@app.get("/")
async def root():

    return {
        "message": "Welcome to MarketPulse Intelligence API",
        "version": "2.0.0",
        "status": "Running"
    }



# DEMAND FORECAST


@app.post("/forecast", response_model=ForecastResponse)
async def forecast_endpoint(request: ForecastRequest):

    try:

        return demand_forecast(
            request,
            ml_models["forecast_model"],
            ml_models["product_mapping"]
        )

    except Exception as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )



# INVENTORY


@app.post("/inventory", response_model=InventoryResponse)
async def inventory_endpoint(request: InventoryRequest):

    try:

        return optimize_inventory(request)

    except Exception as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )



# DYNAMIC PRICING


@app.post("/pricing", response_model=PricingResponse)
async def pricing_endpoint(request: PricingRequest):

    try:

        return dynamic_pricing(request)

    except Exception as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )



# LOGISTICS


@app.post("/logistics", response_model=LogisticsResponse)
async def logistics_endpoint(request: LogisticsRequest):

    try:

        return optimize_logistics(request)

    except Exception as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )



# PRICE PARITY


@app.post("/parity", response_model=ParityResponse)
async def parity_endpoint(request: ParityRequest):

    try:

        return monitor_parity(request)

    except Exception as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

# MARKETPULSE INTELLIGENCE ENGINE


@app.post("/marketpulse/intelligence")
async def intelligence(request: MarketPulseRequest):

    return run_marketpulse_engine(
        request.forecast,
        request.logistics,
        ml_models["forecast_model"],
        ml_models["product_mapping"]
    )

# RUN SERVER


if __name__ == "__main__":

    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )