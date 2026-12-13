import os
import tempfile
import unittest

import app as voltcare_app
import db


class VoltCareRoutesTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.orig_db_path = db.DB_PATH
        db.DB_PATH = os.path.join(self.temp_dir.name, "test_voltcare.db")
        db.init_db()
        voltcare_app.app.config["TESTING"] = True
        self.client = voltcare_app.app.test_client()

    def tearDown(self):
        db.DB_PATH = self.orig_db_path
        self.temp_dir.cleanup()

    def test_get_pages_return_200(self):
        for path in [
            "/",
            "/dashboard",
            "/analisis",
            "/analisis?preset=sedang",
            "/riwayat",
            "/metode",
            "/panduan",
        ]:
            resp = self.client.get(path)
            self.assertEqual(resp.status_code, 200, f"Failed on {path}")

    def test_analyze_flow_and_history_cleanup(self):
        resp = self.client.post(
            "/analyze",
            data={
                "device_label": "UnitTest Phone",
                "temperature": "45",
                "battery_age": "4",
                "usage_intensity": "90",
                "charging_cycles": "1300",
            },
            follow_redirects=True,
        )
        self.assertEqual(resp.status_code, 200)
        body = resp.get_data(as_text=True)
        self.assertIn("UnitTest Phone", body)
        self.assertIn("Kategori Tinggi", body)
        self.assertIn("R13", body)

        bad_resp = self.client.post(
            "/analyze",
            data={
                "temperature": "99",
                "battery_age": "2",
                "usage_intensity": "50",
                "charging_cycles": "500",
            },
        )
        self.assertEqual(bad_resp.status_code, 400)

    def test_session_isolation_between_users(self):
        client_a = voltcare_app.app.test_client()
        client_b = voltcare_app.app.test_client()

        resp_a = client_a.post(
            "/analyze",
            data={
                "device_label": "Private Phone A",
                "temperature": "25",
                "battery_age": "0.5",
                "usage_intensity": "20",
                "charging_cycles": "100",
            },
            follow_redirects=False,
        )
        self.assertEqual(resp_a.status_code, 302)
        result_path = resp_a.headers["Location"]

        # User A can view their own result and history
        self.assertEqual(client_a.get(result_path).status_code, 200)
        self.assertIn("Private Phone A", client_a.get("/riwayat").get_data(as_text=True))

        # User B cannot view User A's result or history
        self.assertEqual(client_b.get(result_path).status_code, 404)
        self.assertNotIn("Private Phone A", client_b.get("/riwayat").get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
