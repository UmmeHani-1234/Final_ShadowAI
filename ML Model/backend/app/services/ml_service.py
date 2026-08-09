from __future__ import annotations
import json
from backend.app.services.artifact_service import artifacts

def record(disease: str, location: str) -> dict:
    r=artifacts.current(disease,location)
    row={k:(None if str(v)=="nan" else v) for k,v in r.to_dict().items()}
    row["date"]=r.date.date().isoformat()
    try: row["shap_top_features"]=json.loads(row.get("shap_top_features") or "[]")
    except json.JSONDecodeError: row["shap_top_features"]=[]
    return row
