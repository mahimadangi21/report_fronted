import sys
sys.path.insert(0, '.')
try:
    from models.schemas import ReportModel, SoftSkillsDerived, AnalyticalSkillsDerived
    print("schemas OK")
except Exception as e:
    print(f"schemas ERROR: {e}")

try:
    from services.evaluator import evaluate_candidate_nlp
    print("evaluator OK")
except Exception as e:
    print(f"evaluator ERROR: {e}")

try:
    from services.html_report import generate_html_report
    print("html_report OK")
except Exception as e:
    print(f"html_report ERROR: {e}")

try:
    from routes.evaluate import router
    print("routes OK")
except Exception as e:
    print(f"routes ERROR: {e}")

try:
    import main
    print("main OK")
except Exception as e:
    print(f"main ERROR: {e}")
