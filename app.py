
import os
import re
import sqlite3
import ipaddress
import joblib
import pandas as pd

from io import BytesIO
from datetime import datetime, timezone
from urllib.parse import urlparse
from xml.sax.saxutils import escape

from flask import (
    Flask, render_template, request,
    redirect, url_for, flash, send_file
)

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer,
    Table, TableStyle, HRFlowable
)

from features import extract_features


# --------------------------------------------------
# APPLICATION CONFIGURATION
# --------------------------------------------------

app = Flask(__name__)

app.secret_key = os.environ.get(
    "FLASK_SECRET_KEY",
    "development-only-change-this-key"
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE_DIR, "phishing_checks.db")
MODEL_PATH = os.path.join(BASE_DIR, "phishing_model.pkl")

model = joblib.load(MODEL_PATH)

SUSPICIOUS_TERMS = {
    "login", "verify", "account", "secure",
    "update", "password", "signin", "banking",
    "confirm", "wallet", "payment"
}


# --------------------------------------------------
# DATABASE
# --------------------------------------------------

def db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS checks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL,
                checked_at TEXT NOT NULL,
                score INTEGER NOT NULL,
                verdict TEXT NOT NULL,
                reasons TEXT NOT NULL
            )
        """)


# --------------------------------------------------
# URL VALIDATION
# --------------------------------------------------

def validate_url(raw):

    raw = raw.strip()

    if not raw or len(raw) > 2048:
        raise ValueError("Enter a valid URL.")

    candidate = (
        raw if "://" in raw
        else "http://" + raw
    )

    if any(ord(c) < 32 for c in candidate):
        raise ValueError("Invalid URL characters.")

    parsed = urlparse(candidate)

    if parsed.scheme not in ("http", "https"):
        raise ValueError("Only HTTP and HTTPS are supported.")

    if not parsed.hostname or " " in candidate:
        raise ValueError("Invalid URL or hostname.")

    if parsed.username or parsed.password:
        raise ValueError(
            "URLs containing embedded credentials are not accepted."
        )

    try:
        parsed.port
    except ValueError:
        raise ValueError("Invalid port number.")

    return candidate


# --------------------------------------------------
# HYBRID DETECTION ENGINE
# --------------------------------------------------

def analyse_url(raw):

    url = validate_url(raw)
    parsed = urlparse(url)
    host = parsed.hostname.lower()

    features = pd.DataFrame([
        extract_features(url)
    ])

    prediction = int(model.predict(features)[0])

    probabilities = model.predict_proba(features)[0]
    ml_score = float(probabilities[1]) * 100

    reasons = []
    heuristic_score = 0

    if parsed.scheme != "https":
        reasons.append("URL does not use HTTPS.")
        heuristic_score += 10

    try:
        ipaddress.ip_address(host)

        reasons.append(
            "Uses an IP address instead of a domain name."
        )
        heuristic_score += 25

    except ValueError:
        pass

    if "@" in parsed.netloc:
        reasons.append("Contains an @ symbol.")
        heuristic_score += 20

    if len(url) > 75:
        reasons.append("Unusually long URL.")
        heuristic_score += 10

    if host.count(".") >= 4:
        reasons.append("Multiple subdomains detected.")
        heuristic_score += 15

    found_terms = [
        term for term in SUSPICIOUS_TERMS
        if re.search(
            rf"\b{re.escape(term)}\b",
            url.lower()
        )
    ]

    if found_terms:
        reasons.append(
            "Suspicious terms detected: "
            + ", ".join(found_terms)
        )

        heuristic_score += min(
            25,
            len(found_terms) * 5
        )

    heuristic_score = min(heuristic_score, 100)

    score = round(
        (0.65 * ml_score)
        + (0.35 * heuristic_score)
    )

    score = max(0, min(100, score))

    verdict = (
        "High risk" if score >= 70
        else "Suspicious" if score >= 40
        else "Lower risk"
    )

    reasons.insert(
        0,
        "ML classification: "
        + ("Phishing." if prediction == 1 else "Legitimate.")
    )

    reasons.append(f"ML model score: {ml_score:.2f}/100.")
    reasons.append(f"Heuristic score: {heuristic_score}/100.")
    reasons.append(
        "Combined score is experimental, not a verified probability."
    )

    return score, verdict, reasons


# --------------------------------------------------
# DASHBOARD STATISTICS
# --------------------------------------------------

def get_statistics():

    with db() as conn:

        total = conn.execute(
            "SELECT COUNT(*) FROM checks"
        ).fetchone()[0]

        high = conn.execute(
            "SELECT COUNT(*) FROM checks WHERE verdict = 'High risk'"
        ).fetchone()[0]

        suspicious = conn.execute(
            "SELECT COUNT(*) FROM checks WHERE verdict = 'Suspicious'"
        ).fetchone()[0]

        lower = conn.execute(
            "SELECT COUNT(*) FROM checks WHERE verdict = 'Lower risk'"
        ).fetchone()[0]

        average = conn.execute(
            "SELECT AVG(score) FROM checks"
        ).fetchone()[0]

    return {
        "total": total,
        "high": high,
        "suspicious": suspicious,
        "lower": lower,
        "average": round(average or 0, 1)
    }


# --------------------------------------------------
# MAIN DASHBOARD
# --------------------------------------------------

@app.route("/", methods=["GET", "POST"])
def index():

    if request.method == "POST":

        raw = request.form.get("url", "")

        try:

            score, verdict, reasons = analyse_url(raw)

            with db() as conn:

                cursor = conn.execute("""
                    INSERT INTO checks
                    (url, checked_at, score, verdict, reasons)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    raw.strip(),
                    datetime.now(timezone.utc).isoformat(
                        timespec="seconds"
                    ),
                    score,
                    verdict,
                    "\n".join(reasons)
                ))

                check_id = cursor.lastrowid

            return redirect(
                url_for("detail", check_id=check_id)
            )

        except ValueError as exc:
            flash(str(exc), "error")

        except Exception:
            app.logger.exception("URL analysis failed")
            flash(
                "Analysis failed. Check application logs.",
                "error"
            )

    with db() as conn:
        checks = conn.execute("""
            SELECT * FROM checks
            ORDER BY id DESC
            LIMIT 10
        """).fetchall()

    stats = get_statistics()

    return render_template(
        "index.html",
        checks=checks,
        stats=stats
    )


# --------------------------------------------------
# INDIVIDUAL ANALYSIS RESULT
# --------------------------------------------------

@app.route("/check/<int:check_id>")
def detail(check_id):

    with db() as conn:
        item = conn.execute(
            "SELECT * FROM checks WHERE id = ?",
            (check_id,)
        ).fetchone()

    if not item:
        return "Check not found", 404

    return render_template(
        "detail.html",
        item=item,
        reasons=item["reasons"].splitlines()
    )


# --------------------------------------------------
# PDF REPORT GENERATION
# --------------------------------------------------

@app.route("/check/<int:check_id>/report")
def download_report(check_id):

    with db() as conn:
        item = conn.execute(
            "SELECT * FROM checks WHERE id = ?",
            (check_id,)
        ).fetchone()

    if not item:
        return "Report not found", 404

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        textColor=colors.HexColor("#17365D"),
        fontSize=23,
        spaceAfter=8
    )

    heading_style = ParagraphStyle(
        "ReportHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#17365D"),
        spaceBefore=16,
        spaceAfter=8
    )

    normal_style = styles["BodyText"]

    story = []

    # Report heading
    story.append(
        Paragraph("PhishGuard", title_style)
    )

    story.append(
        Paragraph(
            "URL Risk Analysis Report",
            styles["Heading2"]
        )
    )

    story.append(Spacer(1, 8))

    story.append(
        Paragraph(
            "Machine-learning-assisted phishing URL assessment.",
            normal_style
        )
    )

    story.append(Spacer(1, 18))

    story.append(HRFlowable(
        width="100%",
        color=colors.HexColor("#4D8CFF")
    ))

    # Analysis information
    story.append(
        Paragraph("Analysis Information", heading_style)
    )

    info_data = [
        ["Report ID", str(item["id"])],
        ["Submitted URL", escape(item["url"])],
        ["Analysis Date", escape(item["checked_at"])],
        ["Risk Score", f'{item["score"]}/100'],
        ["Risk Verdict", escape(item["verdict"])]
    ]

    info_table = Table(
        info_data,
        colWidths=[45 * mm, 115 * mm]
    )

    info_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1),
         colors.HexColor("#E8EEF9")),
        ("TEXTCOLOR", (0, 0), (-1, -1),
         colors.HexColor("#172B4D")),
        ("GRID", (0, 0), (-1, -1), 0.5,
         colors.HexColor("#CCD6E5")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 9)
    ]))

    story.append(info_table)

    # Risk assessment
    story.append(
        Paragraph("Risk Assessment", heading_style)
    )

    story.append(
        Paragraph(
            f"<b>Risk score:</b> {item['score']}/100",
            normal_style
        )
    )

    story.append(Spacer(1, 8))

    story.append(
        Paragraph(
            f"<b>Classification:</b> {escape(item['verdict'])}",
            normal_style
        )
    )

    # Findings
    story.append(
        Paragraph("Detection Findings", heading_style)
    )

    reasons = item["reasons"].splitlines()

    for reason in reasons:
        story.append(
            Paragraph(
                "&#8226; " + escape(reason),
                normal_style
            )
        )
        story.append(Spacer(1, 6))

    # Disclaimer
    story.append(
        Paragraph("Important Disclaimer", heading_style)
    )

    story.append(
        Paragraph(
            "This report contains an experimental machine-learning "
            "and heuristic-based URL assessment. A low-risk result "
            "does not guarantee that a website is safe. The score "
            "is not a verified probability of malicious activity.",
            normal_style
        )
    )

    story.append(Spacer(1, 20))

    story.append(HRFlowable(
        width="100%",
        color=colors.HexColor("#CCD6E5")
    ))

    story.append(Spacer(1, 8))

    story.append(
        Paragraph(
            "Generated by PhishGuard | Educational Cybersecurity Project",
            styles["Italic"]
        )
    )

    document.build(story)

    buffer.seek(0)

    return send_file(
        buffer,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"PhishGuard_Report_{check_id}.pdf"
    )


# --------------------------------------------------
# APPLICATION START
# --------------------------------------------------

if __name__ == "__main__":

    init_db()

    app.run(
        debug=True
    )
