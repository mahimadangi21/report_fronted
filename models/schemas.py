from pydantic import BaseModel
from typing import List, Optional


class SoftSkillsDerived(BaseModel):
    confidence: str
    communication: str
    pressureHandling: str

class AnalyticalSkillsDerived(BaseModel):
    approachAttitude: str
    problemSolving: str
    resultOriented: str

class GenerateReportRequest(BaseModel):
    transcript: str
    resume_score: float
    coding_score: float
    mcq_score: float
    resume_text: Optional[str] = None
    candidate_name: Optional[str] = None
    candidate_id: Optional[str] = None
    position: Optional[str] = None
    company: Optional[str] = "Kadel Labs Private Limited"
    interview_date: Optional[str] = None
    remarks: Optional[str] = None

class ScoresModels(BaseModel):
    resume_score: float
    coding_score: float
    mcq_score: float
    transcript_score: float      # NLP-derived quality score
    overall_score: float          # weighted: coding×0.30 + mcq×0.25 + resume×0.20 + transcript×0.25

class AnalysisModel(BaseModel):
    sentiment: str
    confidence_level: str
    clarity_level: str
    strengths: List[str]
    weaknesses: List[str]

class RecommendationModel(BaseModel):
    decision: str
    reason: str
    risk_level: str

class InsightsModel(BaseModel):
    candidate_summary: str
    improvement_suggestions: List[str]
    technologies_mentioned: List[str]   # extracted from transcript
    domains_covered: List[str]          # e.g. ["Data Engineering", "Cloud"]

class ReportModel(BaseModel):
    role: str
    scores: ScoresModels
    analysis: AnalysisModel
    soft_skills: SoftSkillsDerived
    analytical_skills: AnalyticalSkillsDerived
    recommendation: RecommendationModel
    insights: InsightsModel

class EvaluationResponse(BaseModel):
    success: bool
    report: ReportModel
