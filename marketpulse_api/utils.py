import joblib
import os


# FILE PATHS


MODEL_PATH = os.path.join("models", "model.pkl")
PRODUCT_MAPPING_PATH = "product_mapping.pkl"


# CACHE


_MODEL = None
_PRODUCT_MAPPING = None



# LOAD TRAINED MODEL


def load_model():
    """
    Load the trained LightGBM forecasting model.
    The model is loaded only once and then cached.
    """

    global _MODEL

    if _MODEL is None:

        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(
                f"Forecast model not found: {MODEL_PATH}"
            )

        _MODEL = joblib.load(MODEL_PATH)

    return _MODEL



# LOAD PRODUCT MAPPING


def load_product_mapping():
    """
    Load the saved product_id mapping.
    Example:
        P31 -> 30
    """

    global _PRODUCT_MAPPING

    if _PRODUCT_MAPPING is None:

        if not os.path.exists(PRODUCT_MAPPING_PATH):
            raise FileNotFoundError(
                f"Product mapping not found: {PRODUCT_MAPPING_PATH}"
            )

        _PRODUCT_MAPPING = joblib.load(PRODUCT_MAPPING_PATH)

    return _PRODUCT_MAPPING