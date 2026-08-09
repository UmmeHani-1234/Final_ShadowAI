from __future__ import annotations
import argparse, json
from pathlib import Path
import pandas as pd
def main():
    p=argparse.ArgumentParser(); p.add_argument("--disease",required=True); p.add_argument("--location",required=True); p.add_argument("--date"); a=p.parse_args()
    f=Path("artifacts/risk_results.csv")
    if not f.exists(): raise SystemExit("Run `python run_pipeline.py` first.")
    d=pd.read_csv(f,parse_dates=["date"]); q=d[(d.disease.str.lower()==a.disease.lower())&(d.location.str.lower()==a.location.lower())]
    if a.date: q=q[q.date.dt.date.astype(str)==a.date]
    if q.empty: raise SystemExit("No prediction available for that disease/location/date.")
    r=q.sort_values("date").iloc[-1]
    print(f"ShadowDoctor AI\n----------------------------\nDisease: {r.disease.title()}\nLocation: {r.location}\nDate: {r.date.date()}\n\nProbability of increased activity: {r.prediction_probability:.1%}\nAnomaly: {r.anomaly_status}\nRegional signal: {r.regional_signal}\nFinal Risk: {r.risk_level}\n\nThis indicates potential increased disease activity; it is not a diagnosis or a confirmed outbreak.")
    if "shap_top_features" in r and pd.notna(r.shap_top_features): print("\nTop contributing factors:\n"+r.shap_top_features)
if __name__=="__main__": main()
