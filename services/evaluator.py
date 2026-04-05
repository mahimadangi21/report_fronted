import re
from models.schemas import (
    ReportModel, ScoresModels, AnalysisModel,
    RecommendationModel, InsightsModel,
    SoftSkillsDerived, AnalyticalSkillsDerived
)
from utils.nlp_utils import (
    extract_skills, analyze_sentiment, DOMAIN_SKILLS, detect_domain
)

DEFAULT_ROLE = "Software Developer"

def extract_candidate_info(transcript: str):
    lines = transcript.strip().split("\n")
    header = lines[0] if lines else ""
    name_match = re.search(r"\((.*?)\)", header)
    candidate_name = name_match.group(1) if name_match else "Anonymous Candidate"
    role_match = re.search(r"Interview - (.*?) \(", header)
    role = role_match.group(1) if role_match else DEFAULT_ROLE
    return candidate_name, role

def _derive_soft_skills(sentiment, confidence_level, clarity_level, transcript_score):
    # Confidence: Reflects both technical clarity and tone
    if transcript_score >= 8.8 and confidence_level == "High":
        confidence = "Extremely Poised & Confident"
    elif transcript_score >= 7.5 or (confidence_level == "High" and sentiment == "Positive"):
        confidence = "Commendable Confidence"
    elif confidence_level == "Medium" or sentiment == "Positive" or transcript_score > 6.0:
        confidence = "Professional & Steady"
    elif confidence_level == "Low" and transcript_score < 4.0:
        confidence = "Needs Soft Skill Coaching"
    else:
        confidence = "Developing Confidence"

    # Communication: Based on clarity and sentiment
    if clarity_level == "High" and transcript_score > 8.0:
        communication = "Excellent / Articulate"
    elif clarity_level == "High" or (clarity_level == "Medium" and sentiment == "Positive"):
        communication = "Good / Proficient"
    elif clarity_level == "Medium" or transcript_score > 5.5:
        communication = "Satisfactory"
    else:
        communication = "Requires Improvement"

    # Pressure Handling: Based on performance under technical inquiry
    if sentiment == "Positive" and transcript_score > 8.0:
        pressure = "Professional Grade"
    elif transcript_score > 6.5 and sentiment != "Negative":
        pressure = "Highly Capable"
    elif sentiment != "Negative" and confidence_level != "Low":
        pressure = "Stable"
    else:
        pressure = "Needs Scrutiny"
    return SoftSkillsDerived(confidence=confidence, communication=communication, pressureHandling=pressure)

def _derive_analytical_skills(sentiment, confidence_level, sorted_domains, technical_gaps, transcript_tech, transcript_score):
    # Approach: Attitude towards problem solving
    gap_count = len(technical_gaps)
    if gap_count == 0 and len(transcript_tech) > 6:
        approach = "Highly Analytical & Proactive"
    elif gap_count <= 1 and sentiment == "Positive":
        approach = "Positive & Solution-Oriented"
    elif sentiment == "Positive" or len(transcript_tech) > 3:
        approach = "Cooperative & Logical"
    else:
        approach = "Passive / Neutral"

    # Problem Solving: Logic application
    if gap_count == 0 and confidence_level == "High":
        problem_solving = "Advanced / Logical"
    elif gap_count <= 2 and confidence_level != "Low":
        problem_solving = "Structured"
    elif gap_count <= 3:
        problem_solving = "Basic"
    else:
        problem_solving = "Weak / Inconsistent"

    # Results Oriented: Commitment to outcome
    domain_count = len(sorted_domains)
    if domain_count >= 3 and transcript_score > 7.5:
        result = "Extremely Goal-Driven"
    elif domain_count >= 1 or transcript_score > 6.0:
        result = "Target-Oriented"
    else:
        result = "Process-Following"
    return AnalyticalSkillsDerived(approachAttitude=approach, problemSolving=problem_solving, resultOriented=result)

def evaluate_candidate_nlp(request_data) -> ReportModel:
    # ── Combined Tech & Soft Skill Extraction ─────────────────────────────
    # Safely extract from both resume and transcript
    r_text = getattr(request_data, "resume_text", "") or ""
    t_text = getattr(request_data, "transcript", "") or ""
    
    resume_tech, resume_soft = extract_skills(r_text)
    transcript_tech, transcript_soft = extract_skills(t_text)
    
    # Combined lists (unique elements)
    combined_tech = list(set(resume_tech + transcript_tech))
    combined_soft = list(set(resume_soft + transcript_soft))

    # Sentiment analysis on transcript
    sentiment, sentiment_score = analyze_sentiment(t_text)
    clarity_level = "Medium"
    if sentiment_score > 0.4:
        clarity_level = "High"
    elif sentiment_score < -0.1:
        clarity_level = "Low"

    transcript_name, transcript_role = extract_candidate_info(t_text)
    candidate_name = getattr(request_data, "candidate_name", None) or transcript_name
    role = getattr(request_data, "position", None) or transcript_role

    resume_score = float(getattr(request_data, "resume_score", 0))
    coding_score = float(getattr(request_data, "coding_score", 0))
    mcq_score    = float(getattr(request_data, "mcq_score", 0))

    # Detect primary domain
    primary_domain = detect_domain(role, t_text)

    uncertainty_markers = [
        "not really sure","don t know","can t remember","not clicking",
        "haven t used","no idea","not recall","haven t implemented",
        "don t have much knowledge","0 knowledge","not sure about it",
        "limited exposure", "not worked on"
    ]
    technical_gaps = []
    lines = t_text.lower().split("\n")
    for i, line in enumerate(lines):
        if any(marker in line for marker in uncertainty_markers):
            topic = "role-specific fundamentals"
            # Look back for context
            for j in range(max(0, i-3), i):
                prev_tech, _ = extract_skills(lines[j])
                if prev_tech:
                    topic = prev_tech[0]
                    break
            if topic not in [t["topic"] for t in technical_gaps]:
                technical_gaps.append({"topic": topic, "context": line.strip()})

    candidate_lines = [l for l in lines if any(x in l.lower() for x in ["candidate", (candidate_name or "").lower(), "a:"])]
    candidate_words = sum(len(l.split()) for l in candidate_lines)
    candidate_text = " ".join(candidate_lines)
    
    # If we isolated candidate lines, re-extract for more precision
    # But only if it's not empty, otherwise keep the full transcript extraction
    if candidate_text.strip():
        transcript_tech, _ = extract_skills(candidate_text)
    else:
        # Fallback words count if no markers found
        candidate_words = sum(len(l.split()) for l in lines)

    domain_coverage = {}
    for domain, skills in DOMAIN_SKILLS.items():
        matched = [s for s in skills if s in transcript_tech]
        if matched:
            domain_coverage[domain] = matched
    sorted_domains = sorted(domain_coverage.keys(), key=lambda d: len(domain_coverage[d]), reverse=True)

    tech_count = len(transcript_tech)

    if candidate_words > 280 or (candidate_words > 150 and tech_count >= 5):
        clarity_level = "High"
    elif candidate_words > 80 or tech_count >= 2:
        clarity_level = "Medium"
    else:
        clarity_level = "Low"

    scores_list = [resume_score, coding_score, mcq_score]
    if min(scores_list) < 4 or len(sorted_domains) == 0:
        confidence_level = "Low"
    elif (max(scores_list) - min(scores_list)) > 3:
        confidence_level = "Medium"
    else:
        confidence_level = "High"

    # ── transcript score (index 0-10) ──────────────────────────────────────────
    t_words = t_text.split()
    t_num_words = len(t_words)
    
    # Base Presence: Reward for participation (starts at 3.5 baseline)
    if t_num_words > 0:
        t_score = 3.5
        if t_num_words > 200: t_score += 1.0
        elif t_num_words > 100: t_score += 0.5
    else:
        t_score = 0.0
        
    # Technical Density Bonus (The core of analysis)
    tech_set = set(transcript_tech or [])
    tech_count = len(tech_set)
    # 0.6 pts per unique tech keyword, capped at 2.5
    t_score += min(2.5, tech_count * 0.6) if tech_count > 0 else 0
    
    # Domain Alignment (Enhanced Robustness)
    primary_skills = DOMAIN_SKILLS.get(primary_domain, [])
    # 1. Primary check: from technical keywords already extracted
    domain_match_count = sum(1 for s in primary_skills if s in tech_set)
    
    # 2. Fallback: direct text search in full transcript for domain skills
    if domain_match_count == 0 and primary_domain != "General":
        t_text_lower = t_text.lower()
        for s in primary_skills:
            if s in t_text_lower:
                domain_match_count += 1
    
    if primary_domain != "General" and domain_match_count >= 1:
        # Reward for being on topic (0.8 per topic match, capped at 3.0)
        t_score += min(3.0, domain_match_count * 0.8)
    elif primary_domain != "General" and domain_match_count == 0 and candidate_words > 50:
        # Penalize only if they talked enough but mentioned nothing relevant
        t_score -= 8.0
    
    # Final quality adjustments
    if sentiment.lower() == "positive": t_score += 0.5
    if clarity_level == "High": t_score += 0.5
            
    transcript_score = float(round(max(1.0, min(10.0, t_score)), 1))

    # ── Overall score — 4-component weighted formula ─────────────────────────
    overall_score = round(
        coding_score * 0.30 + mcq_score * 0.25 +
        resume_score * 0.20 + transcript_score * 0.25,
        1
    )
    
    # Critical Domain Alignment Decision Logic
    # (Using the robust domain_match_count calculated above)
    domain_mismatch = (primary_domain != "General" and domain_match_count == 0)
    
    print(f"  [DEBUG] Role: {primary_domain} | Matches: {domain_match_count} | Mismatch: {domain_mismatch}")

    soft_skills_derived = _derive_soft_skills(sentiment, confidence_level, clarity_level, transcript_score)
    analytical_derived  = _derive_analytical_skills(sentiment, confidence_level, sorted_domains, technical_gaps, tech_set, transcript_score)

    # BLOCK HIRES for domain mismatches regardless of other scores
    if domain_mismatch:
        decision = "Not Recommended (Domain Mismatch)"
    elif overall_score >= 8.5:
        decision = "Strong Hire"
    elif overall_score >= 7.2:
        decision = "Hire"
    elif overall_score >= 5.8:
        decision = "Potential Hold"
    else:
        decision = "Not Recommended"

    risk_level = "Low"
    if coding_score < 5.0 or len(sorted_domains) < 1 or domain_mismatch:
        risk_level = "High"
    elif sentiment == "Negative" or clarity_level == "Low" or len(technical_gaps) >= 2:
        risk_level = "Medium"

    reason = (f"Overall {overall_score}/10 | Sentiment: {sentiment} | "
              f"Domain: {primary_domain} | Risk: {risk_level}")

    strengths = []
    if coding_score >= 8:  strengths.append(f"Exceptional coding proficiency ({coding_score}/10)")
    elif coding_score >= 7: strengths.append(f"Demonstrated solid implementation skills")
    
    if mcq_score >= 8:  strengths.append(f"Strong theoretical grasp of core concepts")
    
    if sentiment == "Positive": strengths.append(f"Maintained a professional and constructive dialogue")
    if clarity_level == "High": strengths.append("Articulate communicator with clear thought process")
    
    # Domain specific strengths
    if primary_domain != "General" and primary_domain in domain_coverage:
        tech_list = ', '.join(domain_coverage[primary_domain][:4])
        strengths.append(f"Core expertise in {primary_domain} stack (mentioned: {tech_list})")
    
    for domain in sorted_domains[:2]:
        if domain == primary_domain: continue
        dm = domain_coverage.get(domain, [])
        tech_list = ', '.join(dm[:3])
        strengths.append(f"Secondary exposure to {domain} — tools: {tech_list}")

    if transcript_score >= 8: strengths.append("High-quality interview responses with significant technical depth")
    if not strengths: strengths.append("Completed the basic assessment criteria")

    weaknesses = []
    if coding_score < 5:  weaknesses.append("Hands-on implementation and algorithmic skills need work")
    if mcq_score < 5:     weaknesses.append("Core theoretical foundation appears inconsistent")
    
    for gap in technical_gaps[:3]:
        t = gap["topic"]
        weaknesses.append(f"Exhibited uncertainty regarding '{t}' fundamentals")
        
    if primary_domain not in sorted_domains and primary_domain != "General":
        weaknesses.append(f"Limited evidence of core {primary_domain} competencies in discussion")
        
    if clarity_level == "Low":
        weaknesses.append("Responses lacked the necessary detail for comprehensive evaluation")
    if not weaknesses:
        weaknesses.append("No major technical or behavioral red flags detected")

    # Better candidate summary
    if domain_mismatch:
        domain_text = f"but failed to demonstrate role-specific expertise in {primary_domain}"
    elif primary_domain != "General":
        domain_text = f"demonstrating expertise in {primary_domain}"
    else:
        domain_text = "with a general technical profile"
        
    candidate_summary = (
        f"{candidate_name} is a {decision} candidate for the {role} position {domain_text}. "
        f"The candidate achieved an overall score of {overall_score}/10, backed by a transcript quality of {transcript_score}/10. "
        f"Key highlights include {'positive engagement and ' if sentiment=='Positive' else ''}depth in {', '.join(sorted_domains[:2]) if sorted_domains else 'general skills'}."
    )

    technologies_mentioned = sorted(set(combined_tech))[:15]
    
    # Ensure primary domain is the focus
    all_domains = sorted_domains[:]
    if primary_domain != "General" and primary_domain not in all_domains:
        all_domains.insert(0, primary_domain)
    elif primary_domain != "General" and primary_domain in all_domains:
        all_domains.remove(primary_domain)
        all_domains.insert(0, primary_domain)
    
    domains_covered = all_domains[:6]

    improvement_suggestions = []
    if mcq_score < 7:
        improvement_suggestions.append(f"Deepen theoretical knowledge in {primary_domain if primary_domain != 'General' else 'role-specific'} standards")
    if coding_score < 7:
        improvement_suggestions.append("Improve coding speed and algorithmic efficiency through regular practice")
    
    for gap in technical_gaps[:2]:
        improvement_suggestions.append(f"Bridge the conceptual gap in '{gap['topic']}' through structured learning")
        
    if clarity_level != "High":
        improvement_suggestions.append("Adopt a more structured communication style (e.g., STAR method) for technical interviews")
    
    if len(sorted_domains) < 3:
        improvement_suggestions.append("Expand technical breadth to include adjacent areas like DevOps or Cloud infrastructure")
    
    if not improvement_suggestions:
        improvement_suggestions.append("Focus on advanced architectural patterns and mentoring to reach the next seniority level")

    return ReportModel(
        role=role,
        scores=ScoresModels(
            resume_score=round(resume_score, 1),
            coding_score=round(coding_score, 1),
            mcq_score=round(mcq_score, 1),
            transcript_score=round(transcript_score, 1),
            overall_score=overall_score,
        ),
        analysis=AnalysisModel(
            sentiment=sentiment,
            confidence_level=confidence_level,
            clarity_level=clarity_level,
            strengths=strengths,
            weaknesses=weaknesses,
        ),
        soft_skills=soft_skills_derived,
        analytical_skills=analytical_derived,
        recommendation=RecommendationModel(decision=decision, reason=reason, risk_level=risk_level),
        insights=InsightsModel(
            candidate_summary=candidate_summary,
            improvement_suggestions=improvement_suggestions,
            technologies_mentioned=technologies_mentioned,
            domains_covered=domains_covered,
        ),
    )

