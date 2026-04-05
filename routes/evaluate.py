from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse
from models.schemas import GenerateReportRequest, EvaluationResponse
from services.evaluator import evaluate_candidate_nlp
from services.html_report import generate_html_report
import traceback
from datetime import datetime

router = APIRouter()

@router.post("/generate-report", response_model=EvaluationResponse)
def generate_report(req: GenerateReportRequest):
    try:
        report = evaluate_candidate_nlp(req)
        return EvaluationResponse(success=True, report=report)
    except Exception as e:
        raise HTTPException(status_code=500, detail={"error": str(e), "details": traceback.format_exc()})

@router.post("/generate-report-html", response_class=HTMLResponse)
def generate_report_html(req: GenerateReportRequest):
    try:
        print(f"[HTML] Candidate: {req.candidate_name or 'Anonymous'}")
        report = evaluate_candidate_nlp(req)
        candidate_name = req.candidate_name or "Anonymous Candidate"
        candidate_id   = req.candidate_id   or "N/A"
        position       = req.position       or report.role
        company        = req.company        or "Kadel Labs Private Limited"
        interview_date = req.interview_date or datetime.now().strftime("%a, %b %d, %Y")
        remarks        = req.remarks        or ""
        print(f"  Overall: {report.scores.overall_score}/10 | "
              f"Sentiment: {report.analysis.sentiment} | "
              f"Confidence skill: {report.soft_skills.confidence} | "
              f"Problem Solving: {report.analytical_skills.problemSolving}")
        html = generate_html_report(
            report=report,
            candidate_name=candidate_name,
            candidate_id=candidate_id,
            position=position,
            company=company,
            interview_date=interview_date,
            remarks=remarks,
        )
        return HTMLResponse(content=html, status_code=200)
    except Exception as e:
        print(f"ERROR: {e}\n{traceback.format_exc()}")
        raise HTTPException(status_code=500, detail={"error": str(e), "details": traceback.format_exc()})
