"""DynamoDB storage for farmers and their alerts.

Tables (defined in template.yaml):
- Farmers: partition key `id`.
- Alerts:  partition key `farmer_id`, sort key `sk` = "<nanosecond time>#<alert id>",
           so a query returns one farmer's alerts in the order they were saved
           (created_at alone has one-second resolution and could tie).
"""

import os
import time
from decimal import Decimal


def to_dynamo(value):
    """DynamoDB rejects Python floats: store them as Decimal."""
    if isinstance(value, float):
        return Decimal(str(value))
    if isinstance(value, dict):
        return {k: to_dynamo(v) for k, v in value.items()}
    if isinstance(value, list):
        return [to_dynamo(v) for v in value]
    return value


def from_dynamo(value):
    """Decimal back to int or float, so it can go out as JSON."""
    if isinstance(value, Decimal):
        if value == value.to_integral_value() and value.as_tuple().exponent >= 0:
            return int(value)
        return float(value)
    if isinstance(value, dict):
        return {k: from_dynamo(v) for k, v in value.items()}
    if isinstance(value, list):
        return [from_dynamo(v) for v in value]
    return value


def alert_sort_key(alert):
    """Zero-padded so string order is time order."""
    return f"{time.time_ns():020d}#{alert['id']}"


class DynamoStore:
    def __init__(self, farmers_table=None, alerts_table=None, resource=None):
        if resource is None:
            import boto3  # in the Lambda runtime; not needed by the unit tests
            resource = boto3.resource("dynamodb")
        self.farmers = resource.Table(farmers_table or os.environ["FARMERS_TABLE"])
        self.alerts = resource.Table(alerts_table or os.environ["ALERTS_TABLE"])

    def put_farmer(self, farmer):
        self.farmers.put_item(Item=to_dynamo(farmer))

    def get_farmer(self, farmer_id):
        item = self.farmers.get_item(Key={"id": farmer_id}).get("Item")
        return from_dynamo(item) if item else None

    def all_farmers(self):
        kwargs = {}
        while True:
            page = self.farmers.scan(**kwargs)
            yield from (from_dynamo(item) for item in page.get("Items", []))
            if "LastEvaluatedKey" not in page:
                return
            kwargs["ExclusiveStartKey"] = page["LastEvaluatedKey"]

    def put_alert(self, farmer_id, alert):
        item = {**alert, "farmer_id": farmer_id, "sk": alert_sort_key(alert)}
        self.alerts.put_item(Item=to_dynamo(item))

    def list_alerts(self, farmer_id, limit=20):
        """A farmer's alerts, newest first."""
        from boto3.dynamodb.conditions import Key

        page = self.alerts.query(
            KeyConditionExpression=Key("farmer_id").eq(farmer_id),
            ScanIndexForward=False,
            Limit=limit,
        )
        alerts = []
        for item in page.get("Items", []):
            item = from_dynamo(item)
            item.pop("farmer_id", None)
            item.pop("sk", None)
            alerts.append(item)
        return alerts


class MemoryStore:
    """Same interface as DynamoStore, kept in memory: for tests and local runs."""

    def __init__(self):
        self.farmers = {}
        self.alerts = {}

    def put_farmer(self, farmer):
        self.farmers[farmer["id"]] = dict(farmer)

    def get_farmer(self, farmer_id):
        farmer = self.farmers.get(farmer_id)
        return dict(farmer) if farmer else None

    def all_farmers(self):
        yield from (dict(f) for f in self.farmers.values())

    def put_alert(self, farmer_id, alert):
        self.alerts.setdefault(farmer_id, []).append(dict(alert))

    def list_alerts(self, farmer_id, limit=20):
        newest_first = list(reversed(self.alerts.get(farmer_id, [])))
        return [dict(a) for a in newest_first[:limit]]
