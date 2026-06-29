# from __future__ import annotations

from typing import Any

from scanner.probing_utils import (
    compute_delta,
    request_probe,
)


SQLI_PAYLOADS: list[str] = [
    "'",
    '"',
    "' OR 1=1--",
    '" OR 1=1--',
    "admin'--",
]


def scan_for_sqli(
    *,
    base_url: str,
    baseline_probe: dict[str, Any] | None = None,
    candidate_params: list[str] | None = None,
    timeout: int = 3,
) -> list[dict]:

    """
    Lightweight SQL Injection scanner.

    Tests query/form parameters using safe payload reflection checks.
    """

    if not candidate_params:
        return []


    findings = []


    # only scan limited params
    candidate_params = candidate_params[:3]


    for param in candidate_params:

        if not param:
            continue


        try:

            baseline = request_probe(
                base_url,
                method="GET",
                params={
                    param: "__NORMAL_VALUE__"
                },
                timeout=timeout,
            )


        except Exception as e:

            print(
                "[SQLI] baseline failed:",
                e
            )

            continue



        for payload in SQLI_PAYLOADS:


            try:

                injected = request_probe(
                    base_url,
                    method="GET",
                    params={
                        param: payload
                    },
                    timeout=timeout,
                )


            except Exception as e:

                print(
                    "[SQLI] request failed:",
                    e
                )

                continue



            delta = compute_delta(
                baseline=baseline,
                injected=injected,
                reflected_marker=payload,
            )



            # Detection rules

            suspicious = (

                delta.reflected

                or abs(delta.length_delta) > 100

                or delta.status_delta != 0

            )



            if suspicious:


                if payload in (
                    "' OR 1=1--",
                    '" OR 1=1--',
                    "admin'--"
                ):

                    severity = "HIGH"

                else:

                    severity = "MEDIUM"



                findings.append(
                    {

                        "type": "SQL_INJECTION",

                        "severity": severity,

                        "description":
                            (
                            f"Possible SQL Injection detected "
                            f"on parameter '{param}'. "
                            f"Payload tested: {payload}"
                            ),

                        "solution":
                            (
                            "Use prepared statements / parameterized queries. "
                            "Validate input and apply least privilege DB access."
                            )

                    }
                )


                # one finding per parameter is enough
                break



    # remove duplicates

    unique = []

    seen = set()


    for item in findings:

        key = (

            item["type"],

            item["severity"],

            item["description"]

        )


        if key not in seen:

            seen.add(key)

            unique.append(item)



    # max 5 results
    return unique[:5]