from __future__ import annotations

from scanner.probing_utils import compute_delta, request_probe


XSS_PAYLOADS = [
    "<xssbb>"
]


def scan_for_xss(
    *,
    base_url: str,
    candidate_params: list[str] | None = None,
    timeout: int = 3,
) -> list[dict]:

    if not candidate_params:
        return []


    findings = []


    for param in candidate_params:

        if not param:
            continue


        # normal baseline request
        baseline = request_probe(
            base_url,
            method="GET",
            params={
                param: "normal_value"
            },
            timeout=timeout
        )


        for payload in XSS_PAYLOADS:

            injected = request_probe(
                base_url,
                method="GET",
                params={
                    param: payload
                },
                timeout=timeout
            )


            delta = compute_delta(
                baseline=baseline,
                injected=injected,
                reflected_marker=payload
            )


            # Only mark XSS when payload is actually reflected
            if delta.reflected:

                findings.append(
                    {
                        "type": "XSS",
                        "severity": "HIGH",
                        "description":
                            f"Possible reflected XSS detected in parameter '{param}'",
                        "solution":
                            "Escape user input before rendering. Use CSP headers and sanitize inputs."
                    }
                )


    return remove_duplicates(findings)



def remove_duplicates(items):

    seen = set()
    unique = []


    for item in items:

        key = (
            item.get("type"),
            item.get("description")
        )

        if key not in seen:
            seen.add(key)
            unique.append(item)


    return unique[:5]