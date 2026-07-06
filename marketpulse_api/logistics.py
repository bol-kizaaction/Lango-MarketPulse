from datetime import datetime, timedelta
import random

from models import (
    LogisticsRequest,
    LogisticsResponse
)


# CARRIER PROFILES


CARRIER_PROFILES = {

    "FedEx": {
        "cost_per_kg": 2.50,
        "speed_days": 2,
        "reliability": 0.95
    },

    "UPS": {
        "cost_per_kg": 2.20,
        "speed_days": 3,
        "reliability": 0.92
    },

    "DHL": {
        "cost_per_kg": 3.00,
        "speed_days": 1,
        "reliability": 0.98
    },

    "USPS": {
        "cost_per_kg": 1.80,
        "speed_days": 4,
        "reliability": 0.85
    }

}



# LOGISTICS OPTIMIZATION


def optimize_logistics(request: LogisticsRequest) -> LogisticsResponse:
    """
    Select the best carrier using:

    - Shipping cost
    - Delivery speed
    - Reliability
    - Customer deadline
    """

    weight = request.package_weight
    deadline = request.delivery_deadline

    current_time = datetime.now()

   
    # AVAILABLE CARRIERS
   

    available = {
        carrier: CARRIER_PROFILES[carrier]
        for carrier in request.available_carriers
        if carrier in CARRIER_PROFILES
    }

    if not available:
        available = CARRIER_PROFILES

   
    # SELECT BEST CARRIER
    

    best_carrier = None
    best_score = float("-inf")

    for carrier, profile in available.items():

        shipping_cost = profile["cost_per_kg"] * weight

        delivery_time = current_time + timedelta(
            days=profile["speed_days"]
        )

        penalty = 0

        if delivery_time > deadline:

            hours_late = (
                delivery_time - deadline
            ).total_seconds() / 3600

            penalty = hours_late * 1000

        score = (
            (profile["reliability"] * 100)
            - shipping_cost
            - penalty
        )

        if score > best_score:

            best_score = score
            best_carrier = carrier


    # FINAL ESTIMATES
    

    profile = CARRIER_PROFILES[best_carrier]

    estimated_cost = (
        profile["cost_per_kg"] *
        weight
    )

    estimated_delivery = current_time + timedelta(
        days=profile["speed_days"]
    )

    tracking_number = (
        f"MP-{random.randint(10000000,99999999)}"
    )

   
    # RESPONSE
   

    return LogisticsResponse(

        order_id=request.order_id,

        selected_carrier=best_carrier,

        estimated_cost=round(
            estimated_cost,
            2
        ),

        estimated_delivery_time=estimated_delivery,

        tracking_number=tracking_number

    )