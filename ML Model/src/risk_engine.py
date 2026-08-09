from __future__ import annotations
import pandas as pd
def apply_risk_engine(d:pd.DataFrame, config:dict)->pd.DataFrame:
    x=d.copy(); p=x.prediction_probability
    # Admissions occur in disease surveillance rows, not a separately connected,
    # participating-hospital aggregate feed. Do not represent them as hospital signal.
    x["hospital_signal"]="UNAVAILABLE"
    high=(p>=config["model_probability_high"]) | (x.anomaly_score>=config["anomaly_z_high"]) | (x.regional_signal=="HIGH")
    medium=(p>=config["model_probability_medium"]) | (x.anomaly_score>=config["anomaly_z_medium"]) | (x.regional_signal=="MEDIUM")
    x["risk_level"]="LOW"; x.loc[medium,"risk_level"]="MEDIUM"; x.loc[high,"risk_level"]="HIGH"
    return x
