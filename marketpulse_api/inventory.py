import math

from models import (
    InventoryRequest,
    InventoryResponse
)



# INVENTORY OPTIMIZATION


def optimize_inventory(request: InventoryRequest) -> InventoryResponse:
    """
    Inventory Optimization

    Calculates:

    - Safety Stock
    - Reorder Point
    - Economic Order Quantity (EOQ)
    - Total Inventory Cost
    """

  
    # INPUTS
   

    demand = request.demand_mean
    demand_std = request.demand_std

    lead_time = request.lead_time_days

    service_level = request.service_level

    holding_cost = request.holding_cost
    order_cost = request.order_cost

    
    # Z SCORE
    

    z_scores = {
        0.90: 1.28,
        0.95: 1.645,
        0.98: 2.05,
        0.99: 2.33
    }

    z = z_scores.get(service_level, 1.645)

    
    # SAFETY STOCK
   

    safety_stock = (
        z *
        demand_std *
        math.sqrt(lead_time)
    )

    
    # REORDER POINT
   

    reorder_point = (
        demand * lead_time
    ) + safety_stock

   
    # EOQ
    

    annual_demand = demand * 365

    annual_holding_cost = holding_cost * 365

    if annual_holding_cost > 0:

        eoq = math.sqrt(
            (
                2 *
                annual_demand *
                order_cost
            ) /
            annual_holding_cost
        )

    else:

        eoq = 0

   
    # TOTAL COST
    

    average_inventory = (eoq / 2) + safety_stock

    total_holding_cost = (
        average_inventory *
        holding_cost
    )

    if eoq > 0:

        ordering_cost = (
            annual_demand /
            eoq
        ) * order_cost

    else:

        ordering_cost = 0

    total_cost = (
        total_holding_cost +
        ordering_cost
    )

    
    # RESPONSE
   

    return InventoryResponse(

        product_id=request.product_id,

        reorder_point=round(reorder_point, 2),

        order_quantity=round(eoq, 2),

        safety_stock=round(safety_stock, 2),

        total_cost=round(total_cost, 2)

    )