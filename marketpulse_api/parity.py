import numpy as np

from models import (
    ParityRequest,
    ParityResponse
)



# PRICE PARITY MONITORING


def monitor_parity(request: ParityRequest) -> ParityResponse:
    """
    Compare your product price with competitors.

    Returns:
        - Whether your price is within tolerance
        - Average price difference
        - Alerts for significant differences
    """

    your_price = request.your_price

    competitor_prices = request.competitor_prices

    tolerance = request.tolerance

    
    # NO COMPETITOR DATA
    

    if not competitor_prices:

        return ParityResponse(

            product_id=request.product_id,

            is_in_parity=True,

            price_gap=0.0,

            alerts=[
                "No competitor pricing data available."
            ]

        )

   
    # AVERAGE COMPETITOR PRICE
    

    prices = list(competitor_prices.values())

    average_price = np.mean(prices)

    price_gap = your_price - average_price

    if average_price > 0:

        gap_percentage = price_gap / average_price

    else:

        gap_percentage = 0

    is_in_parity = abs(gap_percentage) <= tolerance

    alerts = []

    
    # OVERALL PARITY
    

    if is_in_parity:

        alerts.append(
            "All prices are within the acceptable tolerance."
        )

    else:

        if gap_percentage > 0:

            alerts.append(
                f"Your price is {gap_percentage*100:.1f}% higher than the average competitor price."
            )

        else:

            alerts.append(
                f"Your price is {abs(gap_percentage)*100:.1f}% lower than the average competitor price."
            )

    
    # PER-COMPETITOR COMPARISON
    

    for competitor, competitor_price in competitor_prices.items():

        if competitor_price <= 0:
            continue

        difference = (
            your_price - competitor_price
        ) / competitor_price

        if abs(difference) > tolerance:

            if difference > 0:

                alerts.append(
                    f"Your price is {difference*100:.1f}% higher than {competitor}."
                )

            else:

                alerts.append(
                    f"Your price is {abs(difference)*100:.1f}% lower than {competitor}."
                )

   
    # RESPONSE
   

    return ParityResponse(

        product_id=request.product_id,

        is_in_parity=is_in_parity,

        price_gap=round(price_gap, 2),

        alerts=alerts

    )