from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime


#from pydantic import BaseModel, Field
#from typing import List, Optional
#from datetime import datetime

# FORECAST


class ForecastRequest(BaseModel):

    product_id: str

    day: int

    month: int

    dayofweek: int

    lag_1: float

    lag_2: float

    lag_3: float

    lag_7: float

    lag_14: float

    roll_mean_7: float

    roll_std_7: float


class ForecastResponse(BaseModel):
    product_id: str

    predicted_demand: float

    confidence_interval_lower: float
    confidence_interval_upper: float



# INVENTORY


class InventoryRequest(BaseModel):
    product_id: str

    demand_mean: float
    demand_std: float

    lead_time_days: int

    service_level: float = 0.95

    holding_cost: float
    order_cost: float


class InventoryResponse(BaseModel):
    product_id: str

    reorder_point: float
    order_quantity: float
    safety_stock: float

    total_cost: float



# DYNAMIC PRICING


class PricingRequest(BaseModel):
    product_id: str

    base_price: float

    current_demand: float

    cost: float

    competitor_prices: List[float]

    elasticity: Optional[float] = None

    market_conditions: Optional[Dict] = None


class PricingResponse(BaseModel):
    product_id: str

    recommended_price: float

    expected_demand: float

    expected_margin: float



# LOGISTICS


class LogisticsRequest(BaseModel):
    order_id: str

    origin: str
    destination: str

    package_weight: float

    package_dimensions: Dict[str, float]

    delivery_deadline: datetime

    available_carriers: List[str]


class LogisticsResponse(BaseModel):
    order_id: str

    selected_carrier: str

    estimated_cost: float

    estimated_delivery_time: datetime

    tracking_number: Optional[str] = None



# PRICE PARITY


class ParityRequest(BaseModel):
    product_id: str

    your_price: float

    competitor_prices: Dict[str, float]

    tolerance: float = 0.05


class ParityResponse(BaseModel):
    product_id: str

    is_in_parity: bool

    price_gap: float

    alerts: List[str]


class MarketPulseRequest(BaseModel):
    forecast: ForecastRequest
    logistics: LogisticsRequest
