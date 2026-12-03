"""Backup delivery for the firstmonarchvalet.com quote form.

AWS Lambda (us-west-2, function URL) "fmv-quote-mailer". The site's form posts here in
parallel with his Make.com webhook, and this emails each request to the business through
SES (sender quotes@firstmonarchvalet.com, Reply-To = the customer).

Env:  TO_EMAIL   where requests go
      FROM_EMAIL verified SES sender on firstmonarchvalet.com
"""
import html
import json
import os
import re

import boto3

ses = boto3.client("sesv2")
LIMITS = {"name": 120, "email": 200, "phone": 40, "eventType": 40, "eventDate": 20, "message": 4000, "page": 300}
TYPES = {"corporate": "Corporate Event", "wedding": "Wedding", "private": "Private Party",
         "hotel": "Hotel/Restaurant", "parking": "Parking Management", "other": "Other"}
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def reply(code, body):
    return {"statusCode": code, "headers": {"Content-Type": "application/json"}, "body": json.dumps(body)}


def handler(event, context):
    if event.get("requestContext", {}).get("http", {}).get("method") != "POST":
        return reply(405, {"ok": False})
    try:
        raw = event.get("body") or ""
        if event.get("isBase64Encoded"):
            import base64
            raw = base64.b64decode(raw).decode("utf-8")
        d = json.loads(raw)
    except Exception:
        return reply(400, {"ok": False})
    if not isinstance(d, dict):
        return reply(400, {"ok": False})
    # Hidden field real visitors never fill in.
    if d.get("company_website"):
        return reply(200, {"ok": True})
    f = {k: str(d.get(k) or "").strip()[:n] for k, n in LIMITS.items()}
    if not f["name"] or not EMAIL_RE.match(f["email"]):
        return reply(400, {"ok": False})

    etype = TYPES.get(f["eventType"], f["eventType"] or "Not given")
    rows = [("Name", f["name"]), ("Email", f["email"]), ("Phone", f["phone"] or "Not given"),
            ("Event type", etype), ("Event date", f["eventDate"] or "Not given"), ("Sent from", f["page"] or "website")]
    text = "New quote request from firstmonarchvalet.com\n\n" + "\n".join(f"{k}: {v}" for k, v in rows) + \
           f"\n\nMessage:\n{f['message'] or '(none)'}\n\nReply to this email to answer {f['name']} directly.\n"
    cells = "".join(f'<tr><td style="padding:4px 12px 4px 0;color:#666">{k}</td><td style="padding:4px 0"><b>{html.escape(v)}</b></td></tr>' for k, v in rows)
    body_html = (f'<div style="font:15px/1.5 Arial,sans-serif;color:#111"><p>New quote request from firstmonarchvalet.com</p>'
                 f'<table>{cells}</table><p style="margin-top:16px"><b>Message</b><br>{html.escape(f["message"] or "(none)").replace(chr(10), "<br>")}</p>'
                 f'<p style="color:#666">Reply to this email to answer {html.escape(f["name"])} directly.</p></div>')

    ses.send_email(
        FromEmailAddress=f"First Monarch Valet Website <{os.environ['FROM_EMAIL']}>",
        Destination={"ToAddresses": [os.environ["TO_EMAIL"]]},
        ReplyToAddresses=[f["email"]],
        Content={"Simple": {
            "Subject": {"Data": f"Quote request: {etype} - {f['name']}"[:200]},
            "Body": {"Text": {"Data": text}, "Html": {"Data": body_html}},
        }},
    )
    return reply(200, {"ok": True})
