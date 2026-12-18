"""Alert email through Amazon SES, in the farmer's language.

SES starts in sandbox mode: it only delivers to verified addresses, so for
anyone else the send fails, is logged, and the alert is kept with
emailed=False. The email links to the farmer's dashboard, which has the
voice note (presigned audio links expire, so they are not put in emails).
"""

import html
import logging
import os

from shared.messages import LEVEL_NAMES, format_temp

log = logging.getLogger(__name__)

SUBJECTS = {
    "mr": "VineShield: {level} — {temp}°C पर्यंत तापमान ({place})",
    "hi": "VineShield: {level} — {temp}°C तक तापमान ({place})",
    "en": "VineShield: {level} — down to {temp}°C ({place})",
}
STEPS_HEADING = {"mr": "काय करावे", "hi": "क्या करें", "en": "What to do"}
DASHBOARD = {
    "mr": "डॅशबोर्ड आणि हिंदी आवाजातील सूचना",
    "hi": "डैशबोर्ड और हिंदी में आवाज़ वाली सूचना",
    "en": "Dashboard and Hindi voice note",
}
FOOTER = {
    "mr": "तापमानाच्या मर्यादा अंदाजे आहेत. उपाय ICAR-राष्ट्रीय द्राक्ष संशोधन केंद्राच्या सल्ल्यावर आधारित आहेत.",
    "hi": "तापमान की सीमाएँ अनुमानित हैं। उपाय ICAR-राष्ट्रीय अंगूर अनुसंधान केंद्र की सलाह पर आधारित हैं।",
    "en": "Thresholds are indicative. Steps follow ICAR-National Research Centre for Grapes advisories.",
}
LEVEL_COLOURS = {"watch": "#b7791f", "warning": "#c05621", "severe": "#b42318"}

_client = None


def sender():
    return os.environ.get("SENDER_EMAIL", "")


def site_url():
    return os.environ.get("SITE_URL", "").rstrip("/")


def get_client():
    global _client
    if _client is None:
        import boto3
        from botocore.config import Config
        _client = boto3.client(
            "sesv2", config=Config(connect_timeout=3, read_timeout=10, retries={"max_attempts": 2}))
    return _client


def dashboard_link(farmer_id):
    base = site_url()
    return f"{base}/#/f/{farmer_id}" if base else ""


def compose(farmer, alert, place):
    """(subject, text body, html body) in the alert's language."""
    lang = alert["lang"] if alert["lang"] in SUBJECTS else "en"
    level = LEVEL_NAMES[lang][alert["level"]]
    temp = format_temp(alert["min_temp_c"])
    subject = SUBJECTS[lang].format(level=level, temp=temp, place=place)
    steps = [a["text"] for a in alert["actions"]]
    link = dashboard_link(farmer["id"])

    text = "\n".join(
        [alert["message"], "", STEPS_HEADING[lang] + ":"]
        + [f"{i}. {s}" for i, s in enumerate(steps, start=1)]
        + ([f"\n{DASHBOARD[lang]}: {link}"] if link else [])
        + ["", FOOTER[lang]]
    )

    e = html.escape
    items = "".join(f"<li style='margin-bottom:8px'>{e(s)}</li>" for s in steps)
    button = (
        f"<p><a href='{e(link)}' style='display:inline-block;background:#4a1d5e;color:#fff;"
        f"padding:10px 16px;border-radius:8px;text-decoration:none'>{e(DASHBOARD[lang])}</a></p>"
        if link else ""
    )
    body = (
        f"<div style='font-family:Mukta,Arial,sans-serif;font-size:17px;line-height:1.5;"
        f"max-width:560px;color:#1f1a24'>"
        f"<p><span style='background:{LEVEL_COLOURS[alert['level']]};color:#fff;"
        f"padding:3px 10px;border-radius:12px;font-weight:bold'>{e(level)}</span> "
        f"<b>{e(temp)}°C</b></p>"
        f"<p style='font-size:19px'><b>{e(alert['message'])}</b></p>"
        f"<p><b>{e(STEPS_HEADING[lang])}</b></p><ol>{items}</ol>"
        f"{button}"
        f"<p style='color:#6b6470;font-size:13px'>{e(FOOTER[lang])}</p></div>"
    )
    return subject, text, body


def send_alert(farmer, alert, place, client=None):
    """Email the alert. True if SES accepted it; never raises."""
    if not sender() or not farmer.get("email"):
        return False
    try:
        subject, text, body = compose(farmer, alert, place)
        (client or get_client()).send_email(
            FromEmailAddress=f"VineShield <{sender()}>",
            Destination={"ToAddresses": [farmer["email"]]},
            Content={"Simple": {
                "Subject": {"Data": subject, "Charset": "UTF-8"},
                "Body": {"Text": {"Data": text, "Charset": "UTF-8"},
                         "Html": {"Data": body, "Charset": "UTF-8"}},
            }},
        )
        return True
    except Exception as err:  # sandbox: unverified recipient; throttling; etc.
        log.warning("email not sent for alert %s: %s", alert.get("id"), err)
        return False
