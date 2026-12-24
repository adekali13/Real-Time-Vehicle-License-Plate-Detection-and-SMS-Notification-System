"""Optional Infobip SMS transport for an educational demonstration."""

import http.client
import json
import os


def send_sms(recipient, message):
    """Return True on a successful API response; default to no network access."""
    if os.getenv("SMS_ENABLED", "0") != "1":
        print("Dry run: SMS not sent.")
        return False

    host = os.getenv("INFOBIP_API_HOST", "").strip()
    key = os.getenv("INFOBIP_API_KEY", "").strip()
    if not host or not key or not recipient:
        raise RuntimeError("Configure INFOBIP_API_HOST, INFOBIP_API_KEY and a test recipient.")

    payload = json.dumps({
        "messages": [{
            "destinations": [{"to": recipient}],
            "from": os.getenv("INFOBIP_SENDER", "ServiceSMS"),
            "text": message,
        }]
    })
    headers = {
        "Authorization": f"App {key}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    conn = http.client.HTTPSConnection(host, timeout=15)
    try:
        conn.request("POST", "/sms/2/text/advanced", payload, headers)
        response = conn.getresponse()
        response.read()
        if not 200 <= response.status < 300:
            raise RuntimeError(f"SMS service returned HTTP {response.status}.")
        return True
    finally:
        conn.close()


if __name__ == "__main__":
    send_sms(os.getenv("DEMO_PHONE", ""), "Educational SMS transport test.")
