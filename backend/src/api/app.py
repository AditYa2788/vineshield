import json
import os
from datetime import datetime, timezone


def handler(event, context):
    body = {
        "message": "नमस्कार! Draksha Kavach API is running.",
        "region": os.environ.get("AWS_REGION", "unknown"),
        "time": datetime.now(timezone.utc).isoformat(),
    }
    return {
        "statusCode": 200,
        "headers": {"content-type": "application/json; charset=utf-8"},
        "body": json.dumps(body, ensure_ascii=False),
    }
