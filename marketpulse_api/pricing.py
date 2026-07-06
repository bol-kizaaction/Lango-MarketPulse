import numpy as np

from models import (
    PricingRequest,
    PricingResponse
)



# DYNAMIC PRICING ENGINE


def dynamic_pricing(request: PricingRequest) -> PricingResponse:
    """
    Dynamic Pricing Engine

    Determines the optimal selling price using:

    - Cost
    - Current demand
    - Competitor prices
    - Price elasticity

    Returns:
        - Recommended price
        - Expected demand
        - Expected profit margin
    """

    
    # INPUTS
   

    base_price = request.base_price
    cost = request.cost
    demand = request.current_demand

    competitor_prices = request.competitor_prices

    elasticity = request.elasticity

   
    # ESTIMATE ELASTICITY
    

    if elasticity is None:

        if competitor_prices:

            average_price = np.mean(competitor_prices)

            if average_price > 0:

                price_ratio = base_price / average_price

                elasticity = -1.5 + (
                    (price_ratio - 1) * 0.5
                )

            else:

                elasticity = -1.5

        else:

            elasticity = -1.5

  
    # OPTIMAL PRICE
   

    if elasticity < -1:

        recommended_price = (
            elasticity /
            (elasticity + 1)
        ) * cost

        if recommended_price < cost:

            recommended_price = cost * 1.10

    else:

        recommended_price = cost * 1.30

    
    # KEEP PRICE REASONABLE
   

    minimum_price = base_price * 0.80
    maximum_price = base_price * 1.20

    recommended_price = max(
        minimum_price,
        min(maximum_price, recommended_price)
    )

    
    # EXPECTED DEMAND
    

    if base_price > 0:

        price_change = (
            recommended_price - base_price
        ) / base_price

    else:

        price_change = 0

    expected_demand = demand * (
        1 + elasticity * price_change
    )

    expected_demand = max(
        0,
        expected_demand
    )

    
    # EXPECTED MARGIN
    

    expected_margin = (
        recommended_price - cost
    ) * expected_demand

   
    # RESPONSE
    

    return PricingResponse(

        product_id=request.product_id,

        recommended_price=round(
            recommended_price,
            2
        ),

        expected_demand=round(
            expected_demand,
            2
        ),

        expected_margin=round(
            expected_margin,
            2
        )

    )