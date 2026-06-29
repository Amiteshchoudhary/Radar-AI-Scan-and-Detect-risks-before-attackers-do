import re
import requests


SECURITY_HEADERS = [
    "Content-Security-Policy",
    "X-Frame-Options",
    "X-Content-Type-Options",
    "Strict-Transport-Security",
]


class ScanTarget:
    def __init__(self, url: str):
        self.url = url


def normalize_url(url: str) -> str:
    url = url.strip()
    if not re.match(r"^https?://", url, re.I):
        url = "https://" + url
    return url


def fetch_target(url: str, timeout: int = 15) -> tuple[str, dict[str, str]]:
    headers = {}
    try:
        resp = requests.get(url, timeout=5, headers={"User-Agent": "Mozilla/5.0"})
        headers = {k: v for k, v in resp.headers.items()}
        return resp.text or "", headers
    except Exception:
        return "", headers


def detect_forms_and_inputs(html: str) -> dict:
    forms = len(re.findall(r"<form\b", html, flags=re.I))
    inputs = len(re.findall(r"<input\b", html, flags=re.I))
    textareas = len(re.findall(r"<textarea\b", html, flags=re.I))
    return {"forms": forms, "inputs": inputs, "textareas": textareas}


def detect_cookies(html: str, response_headers: dict[str, str]) -> dict:
    cookies_header = response_headers.get("Set-Cookie", "")
    has_cookies = bool(cookies_header)
    return {"has_cookies": has_cookies, "set_cookie": cookies_header[:500]}


def detect_scripts_and_inline_events(html: str) -> dict:
    scripts = len(re.findall(r"<script\b", html, flags=re.I))
    inline_events = len(re.findall(r"on[a-z]+\s*=", html, flags=re.I))
    return {"scripts": scripts, "inline_events": inline_events}


def extract_candidate_query_params(url: str) -> list[str]:
    """Extract query param names from the normalized URL."""
    from urllib.parse import urlparse, parse_qsl

    try:
        parsed = urlparse(url)
        return sorted({k for k, _ in parse_qsl(parsed.query, keep_blank_values=True)})
    except Exception:
        return []


def extract_candidate_form_params(html: str) -> list[str]:
    """Best-effort extraction of input names from the first page HTML."""
    if not html:
        return []

    # names inside input/select/textarea
    import re

    names = re.findall(r"(?:name|id)=[\"']([^\"']+)[\"']", html, flags=re.I)
    # filter overly long/noisy
    cleaned = [n for n in names if n and len(n) <= 80]
    # de-dup
    return sorted(set(cleaned))



def analyze_headers(response_headers: dict[str, str]) -> dict:
    out = {}
    for h in SECURITY_HEADERS:
        out[h] = (response_headers.get(h) is not None, response_headers.get(h, ""))
    return out

