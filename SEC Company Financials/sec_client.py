# sec_client.py: a polite, cached request helper for the SEC's data APIs

import json
import time
from pathlib import Path

import requests

from sec_config import USER_AGENT               # your name and email, kept out of GitHub

CACHE_DIR = Path("cache")
CACHE_DIR.mkdir(exist_ok=True)

HEADERS = {"User-Agent": USER_AGENT, "Accept-Encoding": "gzip, deflate"}
PAUSE = 0.2                  # seconds between live requests: at most 5 a second
MAX_AGE_HOURS = 24           # reuse a saved copy for up to a day

def get_json(url, cache_name):
    """Fetch JSON from the SEC, reusing a recent saved copy when there is one."""
    cache_file = CACHE_DIR / f"{cache_name}.json"
    if cache_file.exists():
        age_hours = (time.time() - cache_file.stat().st_mtime) / 3600
        if age_hours < MAX_AGE_HOURS:
            return json.loads(cache_file.read_text(encoding="utf-8"))

    time.sleep(PAUSE)
    try:
        response = requests.get(url, headers=HEADERS, timeout=20)
        response.raise_for_status()
    except requests.RequestException as error:
        print(f"Request failed for {url}: {error}")
        return None

    data = response.json()
    cache_file.write_text(json.dumps(data), encoding="utf-8")
    return data