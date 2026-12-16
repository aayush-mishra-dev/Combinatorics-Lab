"""
Visitor counter.

Each new visit is counted once. The visitor's IP address is used for a moment to look up
their country, then thrown away: only the date and the country are ever saved.

Where the counts are kept:
  * On your computer: in visits.json next to the app.
  * Online: in a free Supabase table, if Supabase keys are in Streamlit's Secrets
    (see README.md). Without them it falls back to visits.json, which Streamlit Cloud
    wipes whenever the app restarts.
"""
import datetime as dt
import ipaddress
import json
import threading
import urllib.request
from pathlib import Path

import streamlit as st

FILE = Path(__file__).resolve().parent.parent / "visits.json"
UNKNOWN = ("ZZZ", "Unknown")             # used when the country can't be worked out
LOCAL_COUNTRY = ("IND", "India")         # visits from your own Wi-Fi or computer count as India
_lock = threading.Lock()


# ------------------------------------------------------------------ storage
def _supabase():
    try:
        cfg = st.secrets["supabase"]
        return cfg["url"].rstrip("/"), cfg["key"]
    except Exception:
        return None


def _sb_request(method, path, body=None):
    url, key = _supabase()
    req = urllib.request.Request(f"{url}/rest/v1/{path}", method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"apikey": key, "Authorization": f"Bearer {key}",
                                          "Content-Type": "application/json", "Prefer": "return=minimal"})
    with urllib.request.urlopen(req, timeout=8) as r:
        data = r.read()
    return json.loads(data) if data else None


def _load_file():
    try:
        return json.loads(FILE.read_text())
    except Exception:
        return []


def _save(row):
    if _supabase():
        try:
            _sb_request("POST", "visits", row)
            return
        except Exception:
            pass
    with _lock:
        rows = _load_file()
        rows.append(row)
        FILE.write_text(json.dumps(rows))


@st.cache_data(ttl=60, show_spinner=False)
def load_visits():
    """All saved visits as a list of {day, iso3, country}. Refreshed about once a minute."""
    if _supabase():
        try:
            return _sb_request("GET", "visits?select=day,iso3,country&limit=100000") or []
        except Exception:
            pass
    with _lock:
        return _load_file()


# ------------------------------------------------------------ country lookup
def _client_ip():
    try:
        fwd = st.context.headers.get("X-Forwarded-For", "")
        if fwd:
            return fwd.split(",")[0].strip()
    except Exception:
        pass
    try:
        return st.context.ip_address
    except Exception:
        return None


def _country(ip):
    if not ip:
        return LOCAL_COUNTRY
    try:
        address = ipaddress.ip_address(ip)
        if address.is_private or address.is_loopback:
            return LOCAL_COUNTRY               # someone on your own Wi-Fi or computer
    except ValueError:
        return UNKNOWN
    try:
        req = urllib.request.Request(f"https://ipapi.co/{ip}/json/", headers={"User-Agent": "combinatorics-lab"})
        with urllib.request.urlopen(req, timeout=5) as r:
            data = json.loads(r.read())
        if data.get("country_code_iso3"):
            return data["country_code_iso3"], data.get("country_name") or data["country_code_iso3"]
    except Exception:
        pass
    return UNKNOWN


def _record(ip):
    iso3, name = _country(ip)
    _save({"day": dt.date.today().isoformat(), "iso3": iso3, "country": name})
    load_visits.clear()


def count_visit():
    """Call once per page load; only the first call in each visit counts."""
    if st.session_state.get("_visit_counted"):
        return
    st.session_state._visit_counted = True
    ip = _client_ip()
    threading.Thread(target=_record, args=(ip,), daemon=True).start()   # never slows the page down
