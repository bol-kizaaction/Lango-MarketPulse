import unittest
from fastapi.testclient import TestClient
from app import app


class ForecastEndpointTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_forecast_returns_success(self):
        payload = {
            "product_id": "P001",
            "store_id": "S01",
            "date": "2026-07-03",
            "historical_sales": [10, 12, 11, 13, 14, 15, 16],
            "external_factors": {"promotion": 1},
        }

        response = self.client.post("/forecast", json=payload)

        self.assertEqual(response.status_code, 200)
        self.assertIn("predicted_demand", response.json())
        self.assertIn("forecast_date", response.json())


if __name__ == "__main__":
    unittest.main()
