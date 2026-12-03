import unittest

from app import create_app


class TestWarehouseApp(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.client = self.app.test_client()

    def test_create_and_list_warehouses(self):
        self.client.post(
            "/warehouses", data={"name": "Food", "capacity": "20"}
        )
        self.client.post(
            "/warehouses", data={"name": "Tools", "capacity": "10"}
        )

        response = self.client.get("/")

        self.assertIn(b"Food", response.data)
        self.assertIn(b"Tools", response.data)
        self.assertIn(b"Saldo: 0", response.data)

    def test_add_and_withdraw_stock(self):
        self.client.post(
            "/warehouses", data={"name": "Food", "capacity": "10"}
        )
        self.client.post("/warehouses/1/stock", data={"action": "add", "amount": "8"})
        self.client.post(
            "/warehouses/1/stock", data={"action": "withdraw", "amount": "3"}
        )

        response = self.client.get("/")

        self.assertIn(b"Saldo: 5.0", response.data)
        self.assertIn(b"Space remaining: 5.0", response.data)

    def test_invalid_warehouse_is_not_created(self):
        self.client.post(
            "/warehouses", data={"name": "Invalid", "capacity": "nan"}
        )

        response = self.client.get("/")

        self.assertNotIn(b"<h3>Invalid</h3>", response.data)
        self.assertIn(b"positive, finite warehouse size", response.data)

    def test_unknown_warehouse_returns_not_found(self):
        response = self.client.post(
            "/warehouses/999/stock", data={"action": "add", "amount": "1"}
        )

        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()
