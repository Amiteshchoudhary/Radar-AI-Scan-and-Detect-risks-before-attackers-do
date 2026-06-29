from __future__ import annotations

from dataclasses import dataclass
from typing import Any
from urllib.parse import urlparse, parse_qsl, urlencode, urlunparse

import requests


@dataclass
class BaselineVsInjected:
    reflected: bool
    length_delta: int
    status_delta: int


def _probe(url: str, *, params: dict[str, Any], timeout: int = 10) -> requests.Response:
    return requests.get(url, params=params, timeout=timeout, headers={"User-Agent": "Mozilla/5.0"}, allow_redirects=True)


def build_param_url(base_url: str, param: str, value: str) -> tuple[str, dict[str, Any]]:
    """Return base_url (same path) + params dict for the given param."""
    parsed = urlparse(base_url)
    q = dict(parse_qsl(parsed.query, keep_blank_values=True))
    q[param] = value
    new_parsed = parsed._replace(query=urlencode(q, doseq=True))
    return (urlunparse(new_parsed), q)


def delta_for_param(base_url: str, param: str, payload: str, *, timeout: int = 10, baseline_value: str = "__BB_BASELINE__") -> BaselineVsInjected:
    # Baseline
    base_url2, base_params = build_param_url(base_url, param, baseline_value)
    injected_url2, injected_params = build_param_url(base_url, param, payload)

    b = _probe(base_url2, params=base_params, timeout=timeout)
    i = _probe(injected_url2, params=injected_params, timeout=timeout)

    reflected = payload.lower() in (i.text or "").lower()
    return BaselineVsInjected(
        reflected=reflected,
        length_delta=len(i.text or "") - len(b.text or ""),
        status_delta=i.status_code - b.status_code,
    )

