import json
import unittest
from datetime import datetime
from decimal import Decimal
from unittest import mock

from api import app
from shared.config import IST
from shared.forecast import ForecastError, fake_cold_forecast
from shared.places import inside_district, place_label
from shared.store import MemoryStore, from_dynamo, to_dynamo


def call(route, body=None, farmer_id=None):
    event = {"routeKey": route}
    if body is not None:
        event["body"] = json.dumps(body)
    if farmer_id is not None:
        event["pathParameters"] = {"id": farmer_id}
    resp = app.handler(event, None)
    return resp["statusCode"], json.loads(resp["body"])


VALID = {"name": "Ramesh Patil", "email": "ramesh@example.com", "lang": "mr", "village_id": "niphad"}


class ApiTestCase(unittest.TestCase):
    def setUp(self):
        self.store = MemoryStore()
        patcher = mock.patch.object(app, "_store", self.store)
        patcher.start()
        self.addCleanup(patcher.stop)


class RegisterTest(ApiTestCase):
    def test_register_with_village(self):
        status, body = call("POST /farmers", VALID)
        self.assertEqual(status, 201)
        farmer = body["farmer"]
        self.assertEqual(len(farmer["id"]), 32)
        self.assertEqual(farmer["village_id"], "niphad")
        self.assertEqual(farmer["place_name"], "Niphad")
        self.assertIsInstance(farmer["lat"], float)
        self.assertIn(farmer["id"], self.store.farmers)

    def test_register_with_map_point(self):
        body = {**VALID, "village_id": None, "lat": 20.10, "lon": 74.08}
        status, resp = call("POST /farmers", body)
        self.assertEqual(status, 201)
        self.assertIsNone(resp["farmer"]["village_id"])
        self.assertTrue(resp["farmer"]["place_name"].startswith("Near "))

    def test_lang_defaults_to_marathi(self):
        body = {k: v for k, v in VALID.items() if k != "lang"}
        self.assertEqual(call("POST /farmers", body)[1]["farmer"]["lang"], "mr")

    def test_validation_errors(self):
        cases = [
            ({"name": "  "}, "invalid_name"),
            ({"name": "x" * 81}, "invalid_name"),
            ({"email": "not-an-email"}, "invalid_email"),
            ({"lang": "fr"}, "invalid_lang"),
            ({"village_id": "atlantis"}, "invalid_location"),
            ({"village_id": None, "lat": 19.0, "lon": 72.8}, "invalid_location"),  # Mumbai
            ({"village_id": None, "lat": 19.53, "lon": 74.0}, "invalid_location"),  # Akole, in the box
            ({"village_id": None, "lat": True, "lon": 74.0}, "invalid_location"),
            ({"village_id": None}, "invalid_location"),
        ]
        for change, code in cases:
            with self.subTest(code=code, change=change):
                status, body = call("POST /farmers", {**VALID, **change})
                self.assertEqual(status, 400)
                self.assertEqual(body["error"], code)
        self.assertEqual(self.store.farmers, {})

    def test_bad_json(self):
        resp = app.handler({"routeKey": "POST /farmers", "body": "{oops"}, None)
        self.assertEqual(resp["statusCode"], 400)


class GetFarmerTest(ApiTestCase):
    def register(self, **change):
        return call("POST /farmers", {**VALID, **change})[1]["farmer"]

    def test_unknown_and_malformed_ids(self):
        self.assertEqual(call("GET /farmers/{id}", farmer_id="0" * 32)[0], 404)
        self.assertEqual(call("GET /farmers/{id}", farmer_id="../etc")[0], 404)

    def test_dashboard_with_forecast(self):
        farmer = self.register()
        forecast = fake_cold_forecast(datetime.now(IST).date())
        with mock.patch.object(app, "fetch_hourly", return_value=forecast):
            status, body = call("GET /farmers/{id}", farmer_id=farmer["id"])
        self.assertEqual(status, 200)
        self.assertEqual(body["thresholds"], {"watch_c": 10.0, "warning_c": 7.0, "severe_c": 4.0})
        self.assertEqual(len(body["nights"]), 2)
        self.assertEqual(body["nights"][0]["level"], "severe")
        self.assertEqual(body["alerts"], [])

    def test_forecast_down_still_answers(self):
        farmer = self.register()
        with mock.patch.object(app, "fetch_hourly", side_effect=ForecastError("down")):
            status, body = call("GET /farmers/{id}", farmer_id=farmer["id"])
        self.assertEqual(status, 200)
        self.assertEqual(body["nights"], [])


class SimulateTest(ApiTestCase):
    def test_simulate_creates_severe_alert_newest_first(self):
        farmer = call("POST /farmers", VALID)[1]["farmer"]
        status, first = call("POST /farmers/{id}/simulate", farmer_id=farmer["id"])
        self.assertEqual(status, 201)
        alert = first["alert"]
        self.assertEqual(alert["level"], "severe")
        self.assertEqual(alert["min_temp_c"], 3.0)
        self.assertTrue(alert["simulated"])
        self.assertEqual(alert["lang"], "mr")
        self.assertIn("निफाड", alert["message"])
        self.assertIn("आज रात्री", alert["message"])
        self.assertTrue(2 <= len(alert["actions"]) <= 4)

        _, second = call("POST /farmers/{id}/simulate", farmer_id=farmer["id"])
        with mock.patch.object(app, "fetch_hourly", side_effect=ForecastError("down")):
            _, dash = call("GET /farmers/{id}", farmer_id=farmer["id"])
        self.assertEqual([a["id"] for a in dash["alerts"]],
                         [second["alert"]["id"], alert["id"]])

    def test_simulate_unknown_farmer(self):
        self.assertEqual(call("POST /farmers/{id}/simulate", farmer_id="f" * 32)[0], 404)


class RoutingTest(unittest.TestCase):
    def test_hello_and_unknown_route(self):
        self.assertEqual(call("GET /hello")[0], 200)
        self.assertEqual(call("DELETE /farmers")[0], 404)


class HelpersTest(unittest.TestCase):
    def test_dynamo_round_trip(self):
        value = {"lat": 20.0794, "n": 3, "t": 3.0, "list": [1.5, {"x": 6.4}]}
        stored = to_dynamo(value)
        self.assertIsInstance(stored["lat"], Decimal)
        self.assertEqual(from_dynamo(stored), value)

    def test_place_label(self):
        self.assertEqual(place_label({"village_id": "niphad"}, "en"), "Niphad")
        pin = {"village_id": None, "lat": 20.10, "lon": 74.08}
        self.assertTrue(place_label(pin, "mr").endswith(" जवळ"))
        self.assertTrue(place_label(pin, "hi").endswith(" के पास"))

    def test_every_village_is_inside_district(self):
        from shared.places import load_villages
        for v in load_villages():
            self.assertTrue(inside_district(v["lat"], v["lon"]), v["id"])


if __name__ == "__main__":
    unittest.main()
