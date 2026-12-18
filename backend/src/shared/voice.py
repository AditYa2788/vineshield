"""Hindi voice note for an alert: Amazon Polly (Kajal, neural) -> MP3 in S3.

Polly has no Marathi voice, so the note is always in Hindi, which Marathi
speakers around Nashik generally understand; the Marathi text stays on screen.
The MP3 is private in S3 and the API hands out short-lived presigned URLs.
"""

import logging
import os

from shared.messages import alert_message, night_phrase
from shared.places import place_label

log = logging.getLogger(__name__)

VOICE_ID = "Kajal"
LANGUAGE = "hi-IN"
MAX_CHARS = 2900  # Polly allows 3000 characters per request
URL_SECONDS = 6 * 3600

_clients = {}


def bucket():
    return os.environ.get("AUDIO_BUCKET", "")


def client(name):
    if name not in _clients:
        import boto3
        from botocore.config import Config
        region = os.environ.get("AWS_REGION", "ap-southeast-2")
        kwargs = {"config": Config(connect_timeout=3, read_timeout=10,
                                   retries={"max_attempts": 2}, signature_version="s3v4")}
        if name == "s3":
            # Regional endpoint, so presigned URLs don't bounce through a redirect.
            kwargs["endpoint_url"] = f"https://s3.{region}.amazonaws.com"
        _clients[name] = boto3.client(name, region_name=region, **kwargs)
    return _clients[name]


def speech_text(farmer, night, actions_hi, today):
    """What Kajal says: the alert in Hindi, then the numbered steps."""
    message = alert_message(
        place_label(farmer, "hi"),
        night_phrase(night["night_of"], today, "hi"),
        night["min_temp_c"],
        night["level"],
        "hi",
    )
    steps = " ".join(f"{i}. {text}" for i, text in enumerate(actions_hi, start=1))
    text = f"{message} {steps}".replace("°C", " डिग्री सेल्सियस")
    return text[:MAX_CHARS]


def audio_key(farmer_id, alert_id):
    return f"audio/{farmer_id}/{alert_id}.mp3"


def synthesize(text, key):
    """Speak `text` and store it at `key`. Returns the key, or None on any failure."""
    if not bucket():
        return None
    try:
        resp = client("polly").synthesize_speech(
            Engine="neural", VoiceId=VOICE_ID, LanguageCode=LANGUAGE,
            OutputFormat="mp3", Text=text,
        )
        client("s3").put_object(
            Bucket=bucket(), Key=key, Body=resp["AudioStream"].read(),
            ContentType="audio/mpeg",
        )
        return key
    except Exception as err:
        log.warning("voice note failed, alert goes out without audio: %s", err)
        return None


def presigned_url(key):
    if not key or not bucket():
        return None
    try:
        return client("s3").generate_presigned_url(
            "get_object", Params={"Bucket": bucket(), "Key": key}, ExpiresIn=URL_SECONDS)
    except Exception as err:
        log.warning("could not presign %s: %s", key, err)
        return None
