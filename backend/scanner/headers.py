from __future__ import annotations

from typing import Any


HEADER_RULES = {
    "Content-Security-Policy": ("present", "Ensure a restrictive CSP to mitigate XSS and data injection."),
    "X-Frame-Options": ("present", "Set X-Frame-Options (DENY/SAMEORIGIN) or use CSP frame-ancestors."),
    "X-Content-Type-Options": ("present", "Set X-Content-Type-Options: nosniff."),
    "Strict-Transport-Security": ("present", "Enable HSTS to enforce HTTPS."),
}


def score_headers(header_map: dict[str, Any]) -> tuple[int, list[dict]]:
    """Return weak-header score contribution (0 or 10) and vulnerabilities."""
    vulnerabilities: list[dict] = []
    missing = []

    for h, (_, _) in HEADER_RULES.items():
        if not header_map.get(h):
            missing.append(h)

    if missing:
        vulnerabilities.append(
            {
                "type": "WEAK_HEADERS",
                "severity": "MEDIUM",
                "description": f"Missing/weak security headers: {', '.join(missing)}",
                "solution": "Add and properly configure security headers: CSP, X-Frame-Options, X-Content-Type-Options, HSTS.",
            }
        )
        return 10, vulnerabilities

    return 0, vulnerabilities

