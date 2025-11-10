import requests
from typing import Any, Dict
from config import BASE_URL, HEALTH_PATH, SINGLE_CALL_PATH, CALL_DETAILS_PATH

# Single shared HTTP session
SESSION = requests.Session()

def check_health(timeout: int = 10) -> Dict[str, Any]:
    """Hit /health to verify the service is up."""
    url = BASE_URL.rstrip('/') + HEALTH_PATH
    r = SESSION.get(url, timeout=timeout)
    r.raise_for_status()
    return r.json()

def trigger_call(payload: dict, timeout: int = 30):
    """POST /single-call with form-data; returns (callId, json)."""
    url = BASE_URL.rstrip('/') + SINGLE_CALL_PATH
    r = SESSION.post(url, data=payload, timeout=timeout)
    r.raise_for_status()
    j = r.json()
    if j.get('callId'):
        return j['callId'], j
    raise RuntimeError(f"Unexpected trigger response: {j}")

def get_call_details(call_id: str, timeout: int = 30):
    """GET /call/details/{callId}; returns JSON (dict) or {'raw_text': ...}."""
    url = BASE_URL.rstrip('/') + CALL_DETAILS_PATH.format(callId=call_id)
    r = SESSION.get(url, timeout=timeout)
    r.raise_for_status()
    try:
        return r.json()
    except Exception:
        return { 'raw_text': r.text }
