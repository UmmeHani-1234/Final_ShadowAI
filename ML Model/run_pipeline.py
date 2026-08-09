from __future__ import annotations
import json, logging
from pathlib import Path
import yaml, joblib, pandas as pd
from src.data_inspection import inspect_workspace
from src.data_loader import load_surveillance, load_population
from src.feature_engineering import make_features
from src.target_generation import add_future_activity_target
from src.train_models import train_one
from src.anomaly_detection import detect_anomalies
from src.regional_intelligence import regional_signals
from src.risk_engine import apply_risk_engine
from src.explainability import shap_explanations
logging.basicConfig(level=logging.INFO,format="%(levelname)s %(message)s")
def main():
    Path("artifacts").mkdir(exist_ok=True); Path("models").mkdir(exist_ok=True)
    cfg=yaml.safe_load(Path("config/risk_config.yaml").read_text()); inspect_workspace()
    obs,quality=load_surveillance(); pop=load_population(); frame,features=make_features(obs,pop); frame=add_future_activity_target(frame)
    horizon=frame[["date","disease","location","future_observation_date","days_ahead","future_7_14d_cases","target_threshold","target"]].copy()
    horizon.to_csv("artifacts/target_validation.csv",index=False)
    metrics={"data_quality":quality,"target_definition":"target=1 when the mean of actual observations dated 7--14 days ahead exceeds the disease/location past-only expanding 75th-percentile confirmed-case baseline. Rows with no observation in that calendar horizon are excluded.","prediction_horizon_days":"7 through 14 inclusive; see artifacts/target_validation.csv.","weather_integration":"UNAVAILABLE: Weather integration requires a compatible date/location key. Weather records cover local points in 2024 whereas surveillance is city-level weekly 2025--2026.","historical_epidemiology_integration":"UNAVAILABLE: Workbook has 2022--2025 sub-city Region/District records but no verified City mapping compatible with the surveillance CSV city aggregation; joining would require assumptions.","hospital_data_integration":"UNAVAILABLE: No dedicated hospital surveillance dataset is currently connected. Admissions remain disease-surveillance fields only.","leakage_prevention":"Features use shifted past observations only; target uses future activity only; chronological 60/20/20 date split; feature imputation fit on train only."}; scored=[]
    for disease in sorted(frame.disease.unique()):
        result, metric=train_one(frame[frame.disease==disease].copy(),features,disease,cfg)
        metrics[disease]=metric
        if result is not None: scored.append(result)
    Path("models/feature_schema.json").write_text(json.dumps({"features":features,"notes":"Weather is not joined: its locations/timestamps have no verified join key/coverage for weekly city surveillance. Population only uses exact census city matches."},indent=2))
    Path("artifacts/model_metrics.json").write_text(json.dumps(metrics,indent=2,default=str))
    if not scored: raise RuntimeError("No disease had enough valid data for leakage-safe model training. See artifacts/model_metrics.json")
    x=pd.concat(scored).sort_values(["disease","location","date"]); x=detect_anomalies(x,cfg); x=regional_signals(x); x=apply_risk_engine(x,cfg)
    explanations=[]
    for disease,part in x.groupby("disease",sort=False):
        bundle=joblib.load(Path("models")/f"{disease}_model.pkl"); explanations.extend(shap_explanations(bundle,part))
    x["shap_top_features"]=[json.dumps(v) for v in explanations]
    x.to_csv("artifacts/predictions.csv",index=False); x[["date","disease","location","anomaly_score","anomaly_status"]].to_csv("artifacts/anomaly_results.csv",index=False); x[["date","disease","location","regional_average_growth","regional_growth_rank_pct","regional_signal"]].to_csv("artifacts/regional_results.csv",index=False); x.to_csv("artifacts/risk_results.csv",index=False)
    logging.info("Pipeline finished. Models/artifacts written; results describe potential activity, not diagnoses or confirmed outbreaks.")
if __name__=="__main__": main()
