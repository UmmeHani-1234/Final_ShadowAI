from __future__ import annotations
from fastapi import APIRouter
from backend.app.services.artifact_service import artifacts
from backend.app.services.ml_service import record
from backend.app.services.risk_service import get_risk
from backend.app.schemas.models import HealthResponse, RiskResponse

router=APIRouter(prefix="/api")
@router.get("/health", response_model=HealthResponse)
def health(): return {"status":"ok","mode":"LOCAL MODEL"}
@router.get("/diseases")
def diseases(): return {"diseases":artifacts.diseases(),"locations":artifacts.locations(),"prediction_horizon":"7–14 Days"}
@router.get("/risk/{disease}/{location}", response_model=RiskResponse)
def risk(disease:str,location:str):
    return get_risk(disease,location)
@router.get("/anomaly/{disease}/{location}")
def anomaly(disease:str,location:str):
    r=record(disease,location); return {k:r.get(k) for k in ["disease","location","date","cases","anomaly_baseline","anomaly_mad","anomaly_score","anomaly_status"]}
@router.get("/regional/{disease}")
def regional(disease:str):
    d=artifacts.regional(disease); cols=[c for c in ["location","date","case_growth_7d","case_growth_14d","population_normalized_cases","regional_growth_rank_pct","regional_signal","regional_city_coverage","regional_population_comparison","nearby_comparison"] if c in d]
    return {"disease":disease.lower(),"results":[{k:(None if str(v)=="nan" else (v.date().isoformat() if hasattr(v,"date") else v)) for k,v in row.items()} for row in d[cols].to_dict("records")]}
@router.get("/explainability/{disease}/{location}")
def explainability(disease:str,location:str):
    r=record(disease,location); return {"disease":r["disease"],"location":r["location"],"prediction_probability":r["prediction_probability"],"contributors":r["shap_top_features"]}
@router.get("/model-health")
def model_health(): return artifacts.metrics()
@router.get("/overview")
def overview(disease:str="dengue",location:str="Mumbai"):
    r=record(disease,location); history=artifacts.history(disease,location).tail(26)
    cols=["date","cases","cases_7d_avg","cases_14d_avg","historical_baseline","prediction_probability","risk_level","case_growth_7d","anomaly_status","regional_growth_rank_pct"]
    return {"current":r,"history":[{k:(None if str(v)=="nan" else (v.date().isoformat() if hasattr(v,"date") else v)) for k,v in row.items()} for row in history[cols].to_dict("records")],"limitations":{"weather":"UNAVAILABLE: Weather integration requires a compatible date/location key.","hospital":"UNAVAILABLE: No dedicated participating-hospital surveillance dataset is connected."}}
@router.get("/alerts")
def alerts():
    d=artifacts._risk().sort_values("date").groupby(["disease","location"],as_index=False).tail(1); q=d[(d.risk_level.isin(["MEDIUM","HIGH"]))|(d.anomaly_status=="ANOMALOUS")]
    return {"alerts":[{"severity":r.risk_level,"disease":r.disease,"location":r.location,"signal":r.anomaly_status,"risk":r.risk_level,"timestamp":"Current analysis"} for r in q.itertuples()]}
@router.get("/intelligence-brief/{disease}/{location}")
def brief(disease:str,location:str):
    r=record(disease,location)
    return {"disease":r["disease"],"location":r["location"],"risk":r["risk_level"],"probability":r["prediction_probability"],"prediction_horizon":"7–14 calendar days","anomaly":r["anomaly_status"],"regional_signal":r["regional_signal"],"hospital_signal":r["hospital_signal"],"primary_shap_signals":r["shap_top_features"],"limitations":["Weather integration requires a compatible date/location key.","No dedicated participating-hospital surveillance dataset is connected."],"disclaimer":"This system indicates potential increased disease activity and is not a diagnosis or confirmation of an outbreak."}
