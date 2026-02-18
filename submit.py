import hashlib
import hmac
import json
import os
from datetime import datetime, timezone

import requests


def build_payload():
    # Capture datetime ONCE to avoid inconsistency between seconds and milliseconds
    now = datetime.now(timezone.utc)
    milliseconds = now.microsecond // 1000
    timestamp = now.strftime("%Y-%m-%dT%H:%M:%S.") + f"{milliseconds:03d}Z"

    payload = {
        "action_run_link": os.environ["ACTION_RUN_LINK"],
        "email": "mosessabila1@gmail.com",
        "name": "Moses Sabila",
        "repository_link": os.environ["REPOSITORY_LINK"],
        "resume_link": "https://drive.google.com/file/d/1nYwySLgMBpuOmmIQPqgxE-Ivz4LfEzA-/view?usp=sharing",
        "timestamp": timestamp,
    }
    return payload


def sign_payload(body: bytes, secret: str) -> str:
    # HMAC-SHA256 of the raw UTF-8-encoded JSON body, using the secret as the key
    digest = hmac.new(
        key=secret.encode("utf-8"),
        msg=body,
        digestmod=hashlib.sha256
    ).hexdigest()
    return f"sha256={digest}"


def submit():
    signing_secret = os.environ.get("SIGNING_SECRET", "hello-there-from-b12")

    payload = build_payload()

    # Canonical JSON: keys sorted alphabetically, compact separators, UTF-8 encoded
    body = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")

    signature = sign_payload(body, signing_secret)

    headers = {
        "Content-Type": "application/json",
        "X-Signature-256": signature,
    }

    print(f"Submitting application for: {payload['name']}")
    print(f"Canonical payload: {body.decode('utf-8')}")
    print(f"Signature: {signature}")

    response = requests.post(
        "https://b12.io/apply/submission",
        data=body,
        headers=headers,
    )

    print(f"Status code: {response.status_code}")
    print(f"Response: {response.text}")

    if response.status_code == 200:
        result = response.json()
        print(f"\n✅ Submission successful!")
        print(f"Receipt: {result.get('receipt')}")
    else:
        print(f"\n❌ Submission failed: {response.status_code} — {response.text}")
        raise SystemExit(1)


if __name__ == "__main__":
    submit()