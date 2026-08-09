"""Risk-facing service boundary; currently supplied by local ML artifacts.

Replace the implementation with a PostgreSQL repository later without changing routes.
"""
from backend.app.services.ml_service import record

def get_risk(disease: str, location: str) -> dict:
    result=record(disease, location)
    return {key:result.get(key) for key in (
        "disease", "location", "date", "prediction_probability", "risk_level",
        "anomaly_status", "regional_signal", "hospital_signal"
    )}
