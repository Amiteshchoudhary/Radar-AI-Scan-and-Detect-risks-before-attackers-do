# from fastapi import APIRouter, Depends, HTTPException
# from pydantic import BaseModel, Field
# from typing import Optional

# from sqlalchemy.orm import Session

# from auth.jwt import get_current_user_id
# from database.database import get_db
# from database.models import Scan
# from scanner.scanner import (
#     analyze_headers,
#     detect_cookies,
#     detect_forms_and_inputs,
#     detect_scripts_and_inline_events,
#     extract_candidate_form_params,
#     extract_candidate_query_params,
#     fetch_target,
#     normalize_url,
# )
# from scanner.sqli import scan_for_sqli
# from scanner.xss import scan_for_xss
# from scanner.headers import score_headers


# router = APIRouter(prefix="", tags=["scan"])


# class ScanRequest(BaseModel):
#     target_url: str = Field(..., min_length=1, max_length=2048)


# class ScanResponse(BaseModel):
#     id: int
#     target_url: str
#     score: int
#     vulnerabilities: list[dict]
#     status: str
#     ai_report_markdown: str = ""


# def compute_security_score(vulnerabilities: list[dict], weak_header_score: int) -> int:
#     # Rule-based scoring per requirements.
#     score = 0
#     # Vulnerability severity contributions are per type.
#     for v in vulnerabilities:
#         t = v.get("type")
#         if t == "SQL_INJECTION":
#             score += 40
#         elif t == "XSS":
#             score += 30
#         elif t == "WEAK_HEADERS":
#             score += 10

#     # ensure weak_header_score (0/10) influences even if headers were scored separately
#     score += weak_header_score

#     # cap 0-100
#     score = max(0, min(100, score))
#     return score


# @router.post("/scan", response_model=ScanResponse)
# def scan_site(
#     payload: ScanRequest,
#     user_id: str = Depends(get_current_user_id),
#     db: Session = Depends(get_db),
# ):
#     normalized = normalize_url(payload.target_url)

#     html, response_headers = fetch_target(normalized)
#     if not html:
#         raise HTTPException(status_code=400, detail="Unable to fetch target URL")

#     # Basic fingerprinting (kept for UI/headers scoring)
#     _form_info = detect_forms_and_inputs(html)
#     _cookie_info = detect_cookies(html, response_headers)
#     _script_info = detect_scripts_and_inline_events(html)
#     _header_analysis = analyze_headers(response_headers)

#     # Real-time probing surface: parameters from URL query + form fields.
#     candidate_params = list(
#         {
#             *extract_candidate_query_params(normalized),
#             *extract_candidate_form_params(html),
#         }
#     )
    

#     vulnerabilities: list[dict] = []

#     vulnerabilities.extend(
#         scan_for_sqli(
#             base_url=normalized,
#             candidate_params=candidate_params,
#             timeout=3,
#         )
#     )
#     vulnerabilities.extend(
#         scan_for_xss(
#             base_url=normalized,
#             candidate_params=candidate_params,
#             timeout=3,
#         )
#     )


#     weak_header_score, header_vulns = score_headers(response_headers)
#     vulnerabilities.extend(header_vulns)

#     # simple hygiene: remove duplicates by (type, description)
#     dedup = {}
#     for v in vulnerabilities:
#         key = (v.get("type"), v.get("description"))
#         dedup[key] = v
#     vulnerabilities = list(dedup.values())

#     score = compute_security_score(vulnerabilities, weak_header_score)

#     status = "completed"
#     scan = Scan(
#         user_id=int(user_id),
#         target_url=normalized,
#         status=status,
#         score=score,
#         vulnerabilities=vulnerabilities,
#         ai_report_markdown="",
#         ai_report_html="",
#     )

#     db.add(scan)
#     db.commit()
#     db.refresh(scan)

#     return ScanResponse(
#         id=scan.id,
#         target_url=scan.target_url,
#         score=scan.score,
#         vulnerabilities=scan.vulnerabilities,
#         status=scan.status,
#         ai_report_markdown=scan.ai_report_markdown,
#     )


# class HistoryItem(BaseModel):
#     id: int
#     url: str
#     date: str
#     score: int
#     status: str


# @router.get("/history", response_model=list[HistoryItem])
# def get_history(
#     user_id: str = Depends(get_current_user_id),
#     db: Session = Depends(get_db),
# ):
#     scans = (
#         db.query(Scan)
#         .filter(Scan.user_id == int(user_id))
#         .order_by(Scan.created_at.desc())
#         .limit(50)
#         .all()
#     )

#     return [
#         {
#             "id": s.id,
#             "url": s.target_url,
#             "date": s.created_at.isoformat() if s.created_at else "",
#             "score": s.score,
#             "status": s.status,
#         }
#         for s in scans
#     ]


# class ReportResponse(BaseModel):
#     id: int
#     target_url: str
#     security_score: int
#     risk_level: str
#     vulnerabilities: list[dict]
#     impact: str
#     fix_recommendation: str
#     report_markdown: str


# def risk_level_from_score(score: int) -> str:
#     if 0 <= score <= 30:
#         return "LOW"
#     if 31 <= score <= 70:
#         return "MEDIUM"
#     return "HIGH"


# @router.get("/report/{scan_id}", response_model=ReportResponse)
# def get_report(
#     scan_id: int,
#     user_id: str = Depends(get_current_user_id),
#     db: Session = Depends(get_db),
# ):
#     scan = db.query(Scan).filter(Scan.id == scan_id, Scan.user_id == int(user_id)).first()
#     if not scan:
#         raise HTTPException(status_code=404, detail="Scan not found")

#     # If report missing, keep rule-based fallback without raising errors.
#     if not scan.ai_report_markdown:
#         from ai.report import build_rule_based_report

#         md, _html = build_rule_based_report(scan.target_url, scan.score, scan.vulnerabilities or [])
#         scan.ai_report_markdown = md
#         db.commit()
#         db.refresh(scan)

#     # Parse impact/fix as simple strings (derived from vulnerabilities)
#     impact = "\n".join(
#         [
#             f"- {v.get('type')} ({v.get('severity')}): {v.get('description')}"
#             for v in (scan.vulnerabilities or [])
#         ]
#     )
#     fix_recommendation = "\n".join(
#         [f"- Fix {v.get('type')}: {v.get('solution')}" for v in (scan.vulnerabilities or [])]
#     )

#     return {
#         "id": scan.id,
#         "target_url": scan.target_url,
#         "security_score": scan.score,
#         "risk_level": risk_level_from_score(scan.score),
#         "vulnerabilities": scan.vulnerabilities or [],
#         "impact": impact,
#         "fix_recommendation": fix_recommendation,
#         "report_markdown": scan.ai_report_markdown,
#     }


from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from sqlalchemy.orm import Session

from auth.jwt import get_current_user_id
from database.database import get_db
from database.models import Scan

from scanner.scanner import (
    analyze_headers,
    detect_cookies,
    detect_forms_and_inputs,
    detect_scripts_and_inline_events,
    extract_candidate_form_params,
    extract_candidate_query_params,
    fetch_target,
    normalize_url,
)

from scanner.sqli import scan_for_sqli
from scanner.xss import scan_for_xss
from scanner.headers import score_headers


router = APIRouter(prefix="", tags=["scan"])


class ScanRequest(BaseModel):
    target_url: str = Field(..., min_length=1, max_length=2048)


class ScanResponse(BaseModel):
    id: int
    target_url: str
    score: int
    vulnerabilities: list[dict]
    status: str
    ai_report_markdown: str = ""


def compute_security_score(
    vulnerabilities: list[dict],
    weak_header_score: int
) -> int:

    score = 0

    for v in vulnerabilities:
        severity = v.get("severity")

        if severity == "CRITICAL":
            score += 50

        elif severity == "HIGH":
            score += 30

        elif severity == "MEDIUM":
            score += 15

        elif severity == "LOW":
            score += 5


    score += weak_header_score

    return max(0, min(100, score))


@router.post("/scan", response_model=ScanResponse)
def scan_site(
    payload: ScanRequest,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):

    normalized = normalize_url(payload.target_url)

    print("\n[SCAN] Target:", normalized)


    # ---------------- FETCH TARGET ----------------

    try:
        html, response_headers = fetch_target(normalized)

    except Exception as e:
        print("[FETCH ERROR]", e)

        raise HTTPException(
            status_code=400,
            detail="Target website is not reachable"
        )


    if not html:

        raise HTTPException(
            status_code=400,
            detail="Unable to fetch target URL"
        )


    print("[SCAN] Target fetched")


    # ---------------- BASIC ANALYSIS ----------------

    detect_forms_and_inputs(html)

    detect_cookies(
        html,
        response_headers
    )

    detect_scripts_and_inline_events(html)

    analyze_headers(response_headers)



    # ---------------- PARAMETERS ----------------


    candidate_params = list(
        {
            *extract_candidate_query_params(normalized),
            *extract_candidate_form_params(html),
        }
    )


    # IMPORTANT:
    # avoid scanning hundreds of inputs

    candidate_params = candidate_params[:3]


    print(
        "[SCAN] Parameters:",
        candidate_params
    )


    vulnerabilities = []



    # ---------------- SQL INJECTION ----------------

    print("[SCAN] SQLi started")


    vulnerabilities.extend(
        scan_for_sqli(
            base_url=normalized,
            candidate_params=candidate_params,
            timeout=3,
        )
    )


    print("[SCAN] SQLi completed")



    # ---------------- XSS ----------------

    print("[SCAN] XSS started")


    vulnerabilities.extend(
        scan_for_xss(
            base_url=normalized,
            candidate_params=candidate_params,
            timeout=3,
        )
    )


    print("[SCAN] XSS completed")



    # ---------------- HEADERS ----------------


    weak_header_score, header_vulns = score_headers(
        response_headers
    )


    vulnerabilities.extend(header_vulns)



    # ---------------- REMOVE DUPLICATES ----------------


    unique = {}

    for v in vulnerabilities:

        key = (
            v.get("type"),
            v.get("description")
        )

        unique[key] = v


    vulnerabilities = list(unique.values())



    score = compute_security_score(
        vulnerabilities,
        weak_header_score
    )



    # ---------------- SAVE DATABASE ----------------


    scan = Scan(

        user_id=int(user_id),

        target_url=normalized,

        status="completed",

        score=score,

        vulnerabilities=vulnerabilities,

        ai_report_markdown="",

        ai_report_html="",
    )


    db.add(scan)

    db.commit()

    db.refresh(scan)



    print(
        "[SCAN] Finished. Score:",
        score
    )



    return ScanResponse(

        id=scan.id,

        target_url=scan.target_url,

        score=scan.score,

        vulnerabilities=scan.vulnerabilities,

        status=scan.status,

        ai_report_markdown=scan.ai_report_markdown,
    )




# ---------------- HISTORY ----------------


class HistoryItem(BaseModel):

    id: int

    url: str

    date: str

    score: int

    status: str



@router.get(
    "/history",
    response_model=list[HistoryItem]
)

def get_history(
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):

    scans = (
        db.query(Scan)
        .filter(
            Scan.user_id == int(user_id)
        )
        .order_by(
            Scan.created_at.desc()
        )
        .limit(50)
        .all()
    )


    return [

        {
            "id": s.id,

            "url": s.target_url,

            "date":
                s.created_at.isoformat()
                if s.created_at else "",

            "score": s.score,

            "status": s.status,
        }

        for s in scans
    ]



# ---------------- REPORT ----------------


class ReportResponse(BaseModel):

    id: int

    target_url: str

    security_score: int

    risk_level: str

    vulnerabilities: list[dict]

    impact: str

    fix_recommendation: str

    report_markdown: str




def risk_level_from_score(score:int):

    if score <= 30:
        return "LOW"

    if score <=70:
        return "MEDIUM"

    return "HIGH"



@router.get(
    "/report/{scan_id}",
    response_model=ReportResponse
)

def get_report(
    scan_id:int,
    user_id:str=Depends(get_current_user_id),
    db:Session=Depends(get_db),
):

    scan = (
        db.query(Scan)
        .filter(
            Scan.id == scan_id,
            Scan.user_id == int(user_id)
        )
        .first()
    )


    if not scan:

        raise HTTPException(
            status_code=404,
            detail="Scan not found"
        )



    if not scan.ai_report_markdown:

        from ai.report import build_rule_based_report


        md,_ = build_rule_based_report(
            scan.target_url,
            scan.score,
            scan.vulnerabilities or []
        )


        scan.ai_report_markdown = md

        db.commit()



    impact = "\n".join(
        [
            f"- {v.get('type')} ({v.get('severity')}): {v.get('description')}"
            for v in scan.vulnerabilities or []
        ]
    )


    fixes = "\n".join(
        [
            f"- Fix {v.get('type')}: {v.get('solution')}"
            for v in scan.vulnerabilities or []
        ]
    )


    return {

        "id":scan.id,

        "target_url":scan.target_url,

        "security_score":scan.score,

        "risk_level":
            risk_level_from_score(scan.score),

        "vulnerabilities":
            scan.vulnerabilities or [],

        "impact":impact,

        "fix_recommendation":fixes,

        "report_markdown":
            scan.ai_report_markdown,
    }