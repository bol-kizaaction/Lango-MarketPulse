from forecast import demand_forecast
from inventory import optimize_inventory
from pricing import dynamic_pricing
from parity import monitor_parity
from logistics import optimize_logistics

from models import (
    InventoryRequest,
    PricingRequest,
    ParityRequest,
    LogisticsRequest
)


def run_marketpulse_engine(
        forecast_request,
        logistics_request,
        model,
        product_mapping
):

    
    # STEP 1, DEMAND FORECASTING
    

    forecast = demand_forecast(
        forecast_request,
        model,
        product_mapping
    )

    
    # STEP 2, INVENTORY OPTIMIZATION
    
  

    inventory_request = InventoryRequest(

        product_id=forecast.product_id,

        demand_mean=forecast.predicted_demand,

        demand_std=forecast.predicted_demand * 0.20,

        lead_time_days=5,

        service_level=0.95,

        holding_cost=0.50,

        order_cost=20

    )

    inventory = optimize_inventory(
        inventory_request
    )

    
    # STEP 3, PRICING
    

    pricing_request = PricingRequest(

        product_id=forecast.product_id,

        base_price=18,

        current_demand=forecast.predicted_demand,

        cost=10,

        competitor_prices=[18.5, 19, 17.8]

    )

    pricing = dynamic_pricing(
        pricing_request
    )

    
    # STEP 4, PRICE PARITY
    

    parity_request = ParityRequest(

        product_id=forecast.product_id,

        your_price=pricing.recommended_price,

        competitor_prices={

            "Amazon":18.5,

            "Jumia":19,

            "Kilimall":17.8

        }

    )

    parity = monitor_parity(
        parity_request
    )

   
    # STEP 5, LOGISTICS
    
    

    logistics = optimize_logistics(
        logistics_request
    )

    
    # RETURN EVERYTHING
    

    return {

        "forecast": forecast,

        "inventory": inventory,

        "pricing": pricing,

        "parity": parity,

        "logistics": logistics

    }