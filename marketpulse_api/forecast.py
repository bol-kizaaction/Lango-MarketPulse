import traceback
import pandas as pd

from models import ForecastRequest, ForecastResponse


# BUILD FEATURE DATAFRAME

def _build_features(request: ForecastRequest, product_mapping):

    if request.product_id not in product_mapping:
        raise ValueError(
            f"Unknown product_id '{request.product_id}'."
        )

    product_code = product_mapping[request.product_id]

    return pd.DataFrame([{
        "product_id": product_code,
        "day": request.day,
        "month": request.month,
        "dayofweek": request.dayofweek,
        "lag_1": request.lag_1,
        "lag_2": request.lag_2,
        "lag_3": request.lag_3,
        "lag_7": request.lag_7,
        "lag_14": request.lag_14,
        "roll_mean_7": request.roll_mean_7,
        "roll_std_7": request.roll_std_7
    }])


# FORECAST FUNCTION

def demand_forecast(
    request: ForecastRequest,
    model,
    product_mapping
) -> ForecastResponse:

    features = _build_features(request, product_mapping)

    print("\n========== INPUT FEATURES ==========")
    print(features)
    print("====================================\n")

    try:
        prediction = float(model.predict(features)[0])

    except Exception:
        traceback.print_exc()
        raise

    # Confidence interval
    margin = prediction * 0.15

    lower = max(0.0, prediction - margin)
    upper = prediction + margin

    return ForecastResponse(
        product_id=request.product_id,
        predicted_demand=prediction,
        confidence_interval_lower=lower,
        confidence_interval_upper=upper
    )