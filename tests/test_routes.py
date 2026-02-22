# tests/test_routes.py
import unittest
from app import create_app  
from app.utils.logger import log_info

class TestRoutes(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.client = self.app.test_client()

    def test_fee_challan_route(self):
        response = self.client.get("/report/fee_challan?from_date=2024-01-01&to_date=2024-12-31")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Fee Challan Report", response.data)  
        log_info("Fee Challan route test passed")

if __name__ == "__main__":
    unittest.main()
