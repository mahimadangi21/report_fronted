"""
writer_html_report.py
Writes services/html_report.py to disk.
Updated V6: Removed all emojis as per user request. Professional Clean Dashboard.
"""

CONTENT = r'''"""
html_report.py — V6: Consolidated Dashboard, No Emojis, Professional Clean.
"""
from datetime import datetime


# ── colour helpers ─────────────────────────────────────────────────────────────
def _c(score: float, of: float = 10.0) -> str:
    p = score / of * 10
    if p >= 7: return "#16a34a"
    if p >= 5.5: return "#d97706"
    return "#dc2626"

def _rating(score: float, of: float = 10.0) -> str:
    p = score / of * 10
    if p >= 9:  return "Excellent"
    if p >= 8:  return "Very Good"
    if p >= 7:  return "Good"
    if p >= 6:  return "Above Average"
    if p >= 5:  return "Average"
    if p >= 4:  return "Below Average"
    if p >= 2.5: return "Poor"
    return "Very Poor"

def _verdict(ov):
    if ov >= 7: return "HIRE",            "#16a34a", "#dcfce7"
    if ov >= 5.5: return "ON HOLD",      "#d97706", "#fef9c3"
    return        "NOT SELECTED",      "#dc2626", "#fee2e2"


# ── skill text → 1-9 ───────────────────────────────────────────────────────────
SKILL_MAP = {
    # Soft Skills (Confidence)
    "extremely poised & confident":9, "commendable confidence":8, "professional & steady":6, "developing confidence":4, "needs soft skill coaching":2,
    "extremely confident":9, "very confident":8, "confident":7, "mildly confident":4,

    # Communication
    "excellent / articulate":9, "good / proficient":8, "satisfactory":6, "requires improvement":3,
    "excellent":9, "good":7, "decent":5, "poor":2,

    # Pressure Handling
    "professional grade":9, "highly capable":8, "stable":6, "needs scrutiny":3,
    "professional":9, "handles well":8, "capable":6, "incapable":2,

    # Analytical Skills (Approach)
    "highly analytical & proactive":9, "positive & solution-oriented":8, "cooperative & logical":6, "passive / neutral":3,
    "highly proactive":9, "very positive":8, "positive":7, "neutral":5, "negative":2,

    # Problem Solving
    "advanced / logical":9, "structured":7, "basic":4, "weak / inconsistent":2,
    "strong":9, "moderate":6, "weak":2,

    # Result Oriented
    "extremely goal-driven":9, "target-oriented":7, "process-following":5,
    "highly enthusiastic":9, "target oriented":7, "low":2
}
def _m(lbl): return SKILL_MAP.get(lbl.lower().strip(), 5)


# ── dot row ────────────────────────────────────────────────────────────────────
def _dot_row(name, label, sc9):
    filled = round(sc9 / 9 * 5)
    c = _c(sc9, 9)
    dots = "".join(
        f'<span style="display:inline-block;width:13px;height:13px;border-radius:50%;'
        f'background:{"#e2e8f0" if i >= filled else c};margin-right:5px"></span>'
        for i in range(5)
    )
    return f"""<div style="display:flex;align-items:center;justify-content:space-between;
        padding:11px 0;border-bottom:1px solid #f1f5f9">
      <div>
        <div style="font-size:13px;font-weight:600;color:#1e293b">{name}</div>
        <div style="font-size:11px;color:#94a3b8;margin-top:2px">{label}</div>
      </div>
      <div>{dots}</div>
    </div>"""


# ── improvement card ───────────────────────────────────────────────────────────
def _card(title, desc, border):
    return f"""<div style="background:#fff;border-radius:12px;padding:18px 20px;
        border-left:4px solid {border};box-shadow:0 2px 12px rgba(0,0,0,0.06);margin-bottom:14px">
      <div style="font-size:14px;font-weight:700;color:#1e293b;margin-bottom:6px">{title}</div>
      <div style="font-size:13px;color:#475569;line-height:1.65">{desc}</div>
    </div>"""

def _suggestion_cards(mcq, coding, resume, transcript_score, soft, analytical, overall):
    cards = []
    if mcq < 6:
        cards.append(_card("Theoretical Knowledge",
            "Core domain knowledge needs strengthening. Focus on concepts, standards, and "
            "fundamentals relevant to this role through structured study.", "#dc2626"))
    else:
        cards.append(_card("Theoretical Knowledge",
            "MCQ performance is strong. Stay current with evolving industry standards "
            "and emerging technologies to maintain this edge.", "#16a34a"))

    if coding < 6:
        cards.append(_card("Coding & Implementation",
            "Hands-on technical skills need improvement. Practice data structures, "
            "algorithms, and system design on LeetCode or HackerRank regularly.", "#dc2626"))
    else:
        cards.append(_card("Coding & Implementation",
            "Implementation skills are solid. Shift focus toward system design, "
            "code optimisation, and scalability patterns for senior readiness.", "#16a34a"))

    if resume < 6:
        cards.append(_card("Resume & Profile",
            "Resume needs refinement. Quantify achievements with impact metrics, "
            "tailor experience descriptions to the target role, and add project outcomes.", "#d97706"))
    else:
        cards.append(_card("Resume & Profile",
            "Resume is well-structured. Add project case studies, measurable outcomes, "
            "and certifications to further strengthen the profile.", "#16a34a"))

    if transcript_score < 6:
        cards.append(_card("Interview Communication",
            "Interview responses lacked sufficient depth or structure. Practice using the "
            "STAR method and conduct mock interviews to improve clarity and confidence.", "#d97706"))

    conf = soft.get("confidence","")
    if any(x in conf.lower() for x in ["mild","low","incapable"]):
        cards.append(_card("Confidence & Presence",
            "Self-presentation needs work. Engage in public speaking practice, mock "
            "interviews, and visibility projects to build professional confidence.", "#d97706"))

    comm = soft.get("communication","")
    if any(x in comm.lower() for x in ["poor","decent"]):
        cards.append(_card("Communication Skills",
            "Communication clarity could be improved. Focus on structured storytelling, "
            "active listening, and translating technical ideas into simple language.", "#d97706"))

    ps = analytical.get("problemSolving","")
    if any(x in ps.lower() for x in ["weak","moderate"]):
        cards.append(_card("Problem Solving",
            "Sharpen analytical thinking using root cause analysis, STAR method, "
            "and logical decomposition. Practice case-study style questions.", "#d97706"))

    if overall >= 7:
        cards.append(_card("Leadership Readiness",
            "Strong overall performance. The candidate shows readiness for expanded "
            "responsibilities. Focus on mentoring, cross-team collaboration, and system ownership.", "#16a34a"))

    return "\n".join(cards[:5])


# ── section heading ─────────────────────────────────────────────────────────────
def _h(title):
    return f"""<div style="font-size:11px;font-weight:700;letter-spacing:2px;text-transform:uppercase;
        color:#1a3a6b;margin:0 0 14px;display:flex;align-items:center;gap:10px">
      {title}
      <span style="flex:1;height:1.5px;background:linear-gradient(90deg,rgba(26,58,107,.18),transparent)"></span>
    </div>"""


# ── tech pill ──────────────────────────────────────────────────────────────────
def _pill(txt, bg="#eff6ff", fg="#1d4ed8", border="#bfdbfe"):
    return (f'<span style="display:inline-block;background:{bg};color:{fg};'
            f'border:1px solid {border};border-radius:50px;padding:3px 11px;'
            f'font-size:11px;font-weight:600;margin:3px 3px 0 0">{txt}</span>')


# ── bullet list ────────────────────────────────────────────────────────────────
def _bullets(items, color="#16a34a"):
    if not items:
        return "<li style='color:#94a3b8;font-size:13px;padding:4px 0'>None identified</li>"
    return "".join(
        f"<li style='font-size:13px;color:#475569;padding:5px 0 5px 18px;"
        f"position:relative;line-height:1.55'>"
        f"<span style='position:absolute;left:0;top:5px;color:{color}'>▸</span>{i}</li>"
        for i in items)


# ── breakdown table row ─────────────────────────────────────────────────────────
def _table_row(label, score, of, desc, stripe=False):
    c = _c(score, of); rt = _rating(score, of)
    pct = round(score / of * 100)
    bg = "#f8fafc" if stripe else "#fff"
    badge_bg = {"#16a34a":"#f0fdf4","#d97706":"#fffbeb","#dc2626":"#fef2f2"}.get(c,"#f8fafc")
    return f"""<tr style="background:{bg}">
      <td style="padding:16px;font-size:14px;font-weight:600;color:#1e293b;
                 border-bottom:1px solid #f1f5f9">{label}</td>
      <td style="padding:16px;font-size:18px;font-weight:800;color:{c};
                 border-bottom:1px solid #f1f5f9;white-space:nowrap">{score}<span style="font-size:11px;color:#94a3b8;font-weight:400">/{of}</span></td>
      <td style="padding:16px;border-bottom:1px solid #f1f5f9">
        <span style="background:{badge_bg};color:{c};border:1px solid {c}33;
                     border-radius:50px;padding:4px 12px;font-size:11px;font-weight:700;white-space:nowrap">{rt}</span>
      </td>
      <td style="padding:16px;border-bottom:1px solid #f1f5f9;min-width:140px">
        <div style="background:#f1f5f9;border-radius:99px;height:10px;overflow:hidden">
          <div style="width:{pct}%;height:100%;background:{c};border-radius:99px"></div>
        </div>
      </td>
      <td style="padding:16px;font-size:12px;color:#64748b;border-bottom:1px solid #f1f5f9">{desc}</td>
    </tr>"""


# ── MAIN GENERATOR ──────────────────────────────────────────────────────────────
def generate_html_report(report, candidate_name, candidate_id,
                          position, company, interview_date, remarks):

    today   = datetime.now().strftime("%B %d, %Y")
    mcq     = report.scores.mcq_score
    coding  = report.scores.coding_score
    resume  = report.scores.resume_score
    ts      = report.scores.transcript_score
    overall = report.scores.overall_score

    verdict_text, verdict_color, verdict_bg = _verdict(overall)
    gc = _c(overall); C = 326.7

    soft = {
        "confidence":       report.soft_skills.confidence,
        "communication":    report.soft_skills.communication,
        "pressureHandling": report.soft_skills.pressureHandling,
    }
    analytical = {
        "approachAttitude": report.analytical_skills.approachAttitude,
        "problemSolving":   report.analytical_skills.problemSolving,
        "resultOriented":   report.analytical_skills.resultOriented,
    }
    suggestions_html = _suggestion_cards(mcq, coding, resume, ts, soft, analytical, overall)
    remarks_safe     = remarks.strip() if remarks and remarks.strip() else report.insights.candidate_summary

    # Technologies & domains
    techs   = report.insights.technologies_mentioned or []
    domains = report.insights.domains_covered        or []
    tech_pills = "".join(_pill(t.title()) for t in techs) or \
                 _pill("No specific technologies detected","#f8fafc","#94a3b8","#e2e8f0")
    domain_pills = "".join(_pill(d,"#fdf4ff","#7c3aed","#e9d5ff") for d in domains) or \
                   _pill("General","#f8fafc","#64748b","#e2e8f0")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width,initial-scale=1.0"/>
  <title>Interview Report — {candidate_name}</title>
  <style>
    *,*::before,*::after{{box-sizing:border-box;margin:0;padding:0}}
    body{{font-family:Arial,Helvetica,sans-serif;background:#f4f6fb;color:#1e293b;padding:28px 14px 60px;min-height:100vh}}
    @keyframes fadeUp{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:translateY(0)}}}}
    .page{{max-width:900px;margin:0 auto;animation:fadeUp .5s ease}}
    .dl{{position:fixed;top:20px;right:22px;z-index:9999;background:#1a3a6b;color:#fff;border:none;
         padding:10px 20px;border-radius:50px;font-size:13px;font-weight:700;cursor:pointer;
         box-shadow:0 4px 16px rgba(26,58,107,.4);display:flex;align-items:center;gap:8px;
         font-family:Arial,Helvetica,sans-serif;transition:transform .2s,box-shadow .2s}}
    .dl:hover{{transform:translateY(-2px);box-shadow:0 8px 22px rgba(26,58,107,.5)}}
    @media print{{body{{background:#fff;padding:0;-webkit-print-color-adjust:exact;print-color-adjust:exact}}.dl{{display:none!important}}.page{{animation:none}}}}
  </style>
</head>
<body>

<button class="dl" onclick="window.print()">
  <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor"
       stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round">
    <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4"/>
    <polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/>
  </svg>
  Download PDF
</button>

<div class="page">

  <!-- ══════════ 1. HEADER ══════════ -->
  <div style="background:linear-gradient(135deg,#1a3a6b 0%,#0d2550 55%,#1a4a8b 100%);
       border-radius:16px;padding:40px;margin-bottom:24px;
       display:flex;justify-content:space-between;align-items:center;gap:20px;
       position:relative;overflow:hidden;box-shadow:0 10px 30px rgba(13,37,80,.2)">
    <div style="position:absolute;inset:0;background:radial-gradient(ellipse at 80% 30%,
        rgba(0,180,216,.15),transparent 65%);pointer-events:none"></div>

    <div style="flex:1;position:relative;z-index:1">
      <div style="margin-bottom:16px">
        <div style="font-size:22px;font-weight:800;background:linear-gradient(135deg,#00b4d8,#90e0ef);
            -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text">
          KadelLabs</div>
        <div style="font-size:10px;color:rgba(255,255,255,.4);letter-spacing:2px;
            text-transform:uppercase;margin-top:2px">Serving Through Technology</div>
      </div>
      <div style="font-size:32px;font-weight:800;color:#fff;letter-spacing:-.5px;
          line-height:1.1;margin-bottom:6px">{candidate_name}</div>
      <div style="font-size:16px;color:#00b4d8;font-weight:600;margin-bottom:18px">
        {position} &nbsp;·&nbsp; {company}</div>
      <div style="display:flex;flex-wrap:wrap;gap:8px">
        <span style="background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.18);
            border-radius:50px;padding:4px 16px;font-size:11px;color:rgba(255,255,255,.85)">
          <span style="color:rgba(255,255,255,.4)">Assessment Date&nbsp;</span>{interview_date}</span>
      </div>
    </div>

    <div style="display:flex;flex-direction:column;align-items:center;gap:14px;
        flex-shrink:0;position:relative;z-index:1">
      <div style="font-size:11px;letter-spacing:2px;text-transform:uppercase;color:rgba(255,255,255,.4);font-weight:700">
        Weighted Overall Score</div>
      <div style="position:relative;width:140px;height:140px">
        <svg width="140" height="140" viewBox="0 0 130 130" style="transform:rotate(-90deg)">
          <defs>
            <linearGradient id="gGrad" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stop-color="{gc}"/>
              <stop offset="100%" stop-color="{gc}cc"/>
            </linearGradient>
          </defs>
          <circle cx="65" cy="65" r="52" fill="none" stroke="rgba(255,255,255,.1)" stroke-width="12"/>
          <circle id="gaugeArc" cx="65" cy="65" r="52" fill="none"
                  stroke="url(#gGrad)" stroke-width="12" stroke-linecap="round"
                  stroke-dasharray="{C}" stroke-dashoffset="{C}"
                  style="transition:stroke-dashoffset 1.6s cubic-bezier(.4,0,.2,1)"/>
        </svg>
        <div style="position:absolute;inset:0;display:flex;flex-direction:column;
            align-items:center;justify-content:center">
          <span id="gaugeNum" style="font-size:34px;font-weight:900;color:#fff;line-height:1">0</span>
          <span style="font-size:12px;color:rgba(255,255,255,.4);margin-top:2px">/10</span>
        </div>
      </div>
      <div style="background:{verdict_bg};color:{verdict_color};border:2px solid {verdict_color};
          border-radius:50px;padding:10px 24px;font-size:14px;font-weight:900;
          letter-spacing:2px;white-space:nowrap;box-shadow:0 4px 12px rgba(0,0,0,0.1)">{verdict_text}</div>
    </div>
  </div>


  <!-- ══════════ 2. CONSOLIDATED SCORE DASHBOARD ══════════ -->
  {_h("Performance Analytics — Unified Score View")}
  <div style="background:#fff;border-radius:16px;overflow:hidden;margin-bottom:24px;
      box-shadow:0 5px 20px rgba(0,0,0,0.05);border:1px solid #e2e8f0">
    <table style="width:100%;border-collapse:collapse">
      <thead>
        <tr style="background:#1a3a6b">
          <th style="padding:16px;text-align:left;font-size:12px;font-weight:700;
              color:rgba(255,255,255,.8);text-transform:uppercase;letter-spacing:1px">Metric</th>
          <th style="padding:16px;text-align:left;font-size:12px;font-weight:700;
              color:rgba(255,255,255,.8);text-transform:uppercase;letter-spacing:1px">Score</th>
          <th style="padding:16px;text-align:left;font-size:12px;font-weight:700;
              color:rgba(255,255,255,.8);text-transform:uppercase;letter-spacing:1px">Rating</th>
          <th style="padding:16px;text-align:left;font-size:12px;font-weight:700;
              color:rgba(255,255,255,.8);text-transform:uppercase;letter-spacing:1px;min-width:140px">Visual Progress</th>
          <th style="padding:16px;text-align:left;font-size:12px;font-weight:700;
              color:rgba(255,255,255,.8);text-transform:uppercase;letter-spacing:1px">Weightage Mapping</th>
        </tr>
      </thead>
      <tbody>
        {_table_row("Coding Skills",  coding, 10, "Hands-on technical & implementation capacity (30%)", False)}
        {_table_row("MCQ Assessment", mcq,    10, "Theoretical foundation & logic proficiency (25%)",    True)}
        {_table_row("Interview Quality", ts,  10, "Transcript depth, clarity & engagement (25%)",         False)}
        {_table_row("Resume Alignment", resume, 10, "Profile structure & experience relevance (20%)",      True)}
        <tr style="background:#f1f5f9">
          <td style="padding:22px 16px;font-size:15px;font-weight:900;color:#0d2550">FINAL AGGREGATE</td>
          <td style="padding:22px 16px;font-size:26px;font-weight:900;color:{_c(overall)}">
            {overall}<span style="font-size:14px;color:#64748b;font-weight:400">/10</span></td>
          <td style="padding:22px 16px">
            <span style="background:{verdict_bg};color:{verdict_color};border:2.5px solid {verdict_color};
                border-radius:50px;padding:6px 18px;font-size:14px;font-weight:900;white-space:nowrap">{verdict_text}</span></td>
          <td style="padding:22px 16px">
            <div style="background:#cbd5e1;border-radius:99px;height:12px;overflow:hidden">
              <div style="width:{round(overall/10*100)}%;height:100%;background:{_c(overall)};border-radius:99px"></div>
            </div>
          </td>
          <td style="padding:22px 16px;font-size:13px;font-weight:700;color:#475569">
            Calculated from all 4 parameters above</td>
        </tr>
      </tbody>
    </table>
  </div>


  <!-- ══════════ 3. TRANSCRIPT ANALYSIS ══════════ -->
  {_h("Interview Context — NLP Insights")}
  <div style="background:#fff;border-radius:12px;padding:24px;margin-bottom:24px;
      box-shadow:0 2px 12px rgba(0,0,0,0.08)">

    <div style="display:flex;gap:14px;margin-bottom:20px;flex-wrap:wrap">
      <div style="flex:1;min-width:200px;background:#f8fafc;border:1px solid #e2e8f0;border-radius:12px;padding:16px">
        <div style="font-size:11px;font-weight:800;color:#64748b;text-transform:uppercase;margin-bottom:10px">Tone & Sentiment</div>
        <div style="display:flex;align-items:center;gap:12px">
          <div style="font-size:18px;font-weight:800;color:{_c(7 if report.analysis.sentiment=='Positive' else 5)}">{report.analysis.sentiment}</div>
        </div>
      </div>
      <div style="flex:1;min-width:200px;background:#f8fafc;border:1px solid #e2e8f0;border-radius:12px;padding:16px">
        <div style="font-size:11px;font-weight:800;color:#64748b;text-transform:uppercase;margin-bottom:10px">Clarity Level</div>
        <div style="display:flex;align-items:center;gap:12px">
          <div style="font-size:18px;font-weight:800;color:{_c(7 if report.analysis.clarity_level=='High' else 5)}">{report.analysis.clarity_level}</div>
        </div>
      </div>
      <div style="flex:1;min-width:200px;background:#f8fafc;border:1px solid #e2e8f0;border-radius:12px;padding:16px">
        <div style="font-size:11px;font-weight:800;color:#64748b;text-transform:uppercase;margin-bottom:10px">Interview Score</div>
        <div style="display:flex;align-items:center;gap:12px">
          <div style="font-size:18px;font-weight:800;color:{_c(ts)}">{ts}/10</div>
        </div>
      </div>
    </div>

    <div style="margin-bottom:16px">
      <div style="font-size:11px;font-weight:700;color:#64748b;text-transform:uppercase;
          letter-spacing:1px;margin-bottom:10px">Key Tech Stacks Detected</div>
      <div style="background:#f1f5f9;padding:14px;border-radius:8px">{tech_pills}</div>
    </div>

    <div>
      <div style="font-size:11px;font-weight:700;color:#64748b;text-transform:uppercase;
          letter-spacing:1px;margin-bottom:10px">Expertise Domains</div>
      <div>{domain_pills}</div>
    </div>
  </div>


  <!-- ══════════ 4. SKILLS ASSESSMENT ══════════ -->
  {_h("Behavioral & Analytical Profile")}
  <div style="display:flex;gap:18px;margin-bottom:24px">
    <div style="flex:1;background:#fdfdfd;border-radius:12px;padding:24px;
        box-shadow:0 4px 15px rgba(0,0,0,0.06);border:1px solid #f1f5f9">
      <div style="font-size:14px;font-weight:800;color:#1e293b;margin-bottom:14px;
          display:flex;align-items:center;gap:10px">
        <span style="width:10px;height:10px;border-radius:50%;background:#00b4d8"></span>
        Soft Skills</div>
      {_dot_row("Confidence Level",   soft["confidence"],       _m(soft["confidence"]))}
      {_dot_row("Communication",      soft["communication"],    _m(soft["communication"]))}
      {_dot_row("Pressure Handling",  soft["pressureHandling"], _m(soft["pressureHandling"]))}
    </div>
    <div style="flex:1;background:#fdfdfd;border-radius:12px;padding:24px;
        box-shadow:0 4px 15px rgba(0,0,0,0.06);border:1px solid #f1f5f9">
      <div style="font-size:14px;font-weight:800;color:#1e293b;margin-bottom:14px;
          display:flex;align-items:center;gap:10px">
        <span style="width:10px;height:10px;border-radius:50%;background:#f4a261"></span>
        Analytical Skills</div>
      {_dot_row("Approach & Attitude", analytical["approachAttitude"], _m(analytical["approachAttitude"]))}
      {_dot_row("Problem Solving",     analytical["problemSolving"],   _m(analytical["problemSolving"]))}
      {_dot_row("Target Orientation",   analytical["resultOriented"],   _m(analytical["resultOriented"]))}
    </div>
  </div>


  <!-- ══════════ 5. STRENGTHS & WEAKNESSES ══════════ -->
  {_h("Evaluation Summary Highlights")}
  <div style="display:flex;gap:18px;margin-bottom:24px">
    <div style="flex:1;background:#fff;border-radius:12px;padding:22px;
        box-shadow:0 4px 12px rgba(0,0,0,0.05);border-top:4px solid #16a34a">
      <div style="font-size:14px;font-weight:800;color:#16a34a;margin-bottom:14px;display:flex;align-items:center;gap:8px">
        Tech Strengths</div>
      <ul style="list-style:none;padding:0">{_bullets(report.analysis.strengths,"#16a34a")}</ul>
    </div>
    <div style="flex:1;background:#fff;border-radius:12px;padding:22px;
        box-shadow:0 4px 12px rgba(0,0,0,0.05);border-top:4px solid #dc2626">
      <div style="font-size:14px;font-weight:800;color:#dc2626;margin-bottom:14px;display:flex;align-items:center;gap:8px">
        Growth Areas</div>
      <ul style="list-style:none;padding:0">{_bullets(report.analysis.weaknesses,"#dc2626")}</ul>
    </div>
  </div>


  <!-- ══════════ 6. IMPROVEMENT SUGGESTIONS ══════════ -->
  {_h("Actionable Roadmap & Suggestions")}
  <div style="margin-bottom:24px">{suggestions_html}</div>


  <!-- ══════════ 7. REMARKS ══════════ -->
  {_h("Conclusion & Interviewer Insights")}
  <div style="background:#fff;border-radius:14px;padding:30px;margin-bottom:24px;
      border-left:5px solid #00b4d8;box-shadow:0 8px 24px rgba(0,180,216,0.08);position:relative">
    <div style="position:absolute;top:15px;left:20px;font-size:80px;color:rgba(0,180,216,0.05);
        font-family:Georgia,serif;line-height:1">"</div>
    <div style="font-size:15px;font-style:italic;color:#334155;line-height:1.8;
        padding-left:15px;position:relative;z-index:1">{remarks_safe}</div>
    <div style="margin-top:20px;padding-left:15px;font-size:12px;color:#94a3b8;
        display:flex;align-items:center;gap:8px">
      <span style="font-weight:800;color:#0d2550">{company} Verified Audit</span> &nbsp;·&nbsp; {interview_date}
    </div>
  </div>


  <!-- ══════════ 8. FOOTER ══════════ -->
  <div style="background:#0d2550;border-radius:12px;padding:24px 30px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:14px">
    <div>
      <div style="font-size:12px;font-weight:800;color:#00b4d8;text-transform:uppercase;letter-spacing:1px;margin-bottom:4px">KadelLabs Hiring Intelligence</div>
      <div style="font-size:11px;color:rgba(255,255,255,0.4)">Full Spectrum Data-Driven Candidate Assessment Report</div>
    </div>
    <div style="text-align:right">
      <div style="font-size:11px;color:rgba(255,255,255,0.5)">System Timestamp: {today}</div>
      <div style="font-size:10px;color:rgba(255,255,255,0.3);margin-top:4px">Confidential for Internal Review Only</div>
    </div>
  </div>

</div>

<script>
  const ov = {overall}, C = {C};
  const arc = document.getElementById('gaugeArc');
  const num = document.getElementById('gaugeNum');
  setTimeout(() => {{
    arc.style.strokeDashoffset = (C*(1-ov/10)).toFixed(2);
    let cur=0, step=ov/50;
    const t=setInterval(()=>{{
      cur = Math.min(cur+step,ov);
      num.textContent = cur.toFixed(1);
      if(cur>=ov){{num.textContent=ov.toFixed(1);clearInterval(t);}}
    }},20);
  }},200);
</script>
</body>
</html>"""

    return html
'''

with open("services/html_report.py", "w", encoding="utf-8") as f:
    f.write(CONTENT)
print("services/html_report.py updated successfully (Emojis Removed)")
