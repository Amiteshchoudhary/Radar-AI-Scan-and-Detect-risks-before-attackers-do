from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

import requests


@dataclass
class ProbeResult:
    status_code: int
    body: str
    headers: dict[str, str]


@dataclass
class Delta:
    reflected: bool
    length_delta: int
    status_delta: int


def safe_get_headers(resp: requests.Response) -> dict[str, str]:
    # Normalize to plain string map
    return {k: v for k, v in (resp.headers or {}).items()}


def request_probe(
    url: str,
    method: str = "GET",
    *,
    params: dict[str, Any] | None = None,
    data: dict[str, Any] | None = None,
    timeout: int = 3
) -> ProbeResult:

    try:
        resp = requests.request(
            method=method,
            url=url,
            params=params,
            data=data,
            timeout=timeout,
            headers={"User-Agent": "Mozilla/5.0"},
            allow_redirects=True,
        )

        return ProbeResult(
            status_code=resp.status_code,
            body=resp.text or "",
            headers=safe_get_headers(resp),
        )

    except requests.exceptions.RequestException as e:
        print("[scanner] request failed:", url, e)

        return ProbeResult(
            status_code=0,
            body="",
            headers={},
        )

def html_contains_unescaped(body: str, needle: str) -> bool:
    if not body:
        return False
    return needle.lower() in body.lower()


def compute_delta(baseline: ProbeResult, injected: ProbeResult, reflected_marker: str) -> Delta:
    reflected = html_contains_unescaped(injected.body, reflected_marker)
    length_delta = len(injected.body or "") - len(baseline.body or "")
    status_delta = injected.status_code - baseline.status_code
    return Delta(reflected=reflected, length_delta=length_delta, status_delta=status_delta)


def extract_urls(html: str) -> list[str]:
    return re.findall(r"https?://[^\s\"']+", html or "")

