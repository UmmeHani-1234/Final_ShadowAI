from __future__ import annotations
import numpy as np
import pandas as pd
def add_future_activity_target(d: pd.DataFrame) -> pd.DataFrame:
    """Label activity 7--14 calendar days ahead, never merely the next available row.

    The future activity is the mean of actual aggregated reporting observations whose
    dates are between current_date + 7 and +14 days, inclusive.  Records without a
    valid observation in this horizon receive no target and are excluded from training.
    """
    d=d.sort_values(["disease","location","date"]).copy()
    d["future_observation_date"] = pd.NaT
    d["days_ahead"] = np.nan
    d["future_7_14d_cases"] = np.nan
    for _, idx in d.groupby(["disease","location"], sort=False).groups.items():
        part=d.loc[idx].sort_values("date")
        dates=part["date"].to_numpy(); values=part["cases"].to_numpy()
        for row_index, current in zip(part.index, dates):
            gaps=(dates-current).astype("timedelta64[D]").astype(int)
            valid=(gaps>=7)&(gaps<=14)
            if valid.any():
                first=np.flatnonzero(valid)[0]
                d.loc[row_index,"future_observation_date"]=dates[first]
                d.loc[row_index,"days_ahead"]=int(gaps[first])
                d.loc[row_index,"future_7_14d_cases"]=float(values[valid].mean())
    g=d.groupby(["disease","location"],group_keys=False)
    d["target_threshold"] = g["cases"].transform(lambda s:s.shift(1).expanding(min_periods=8).quantile(.75))
    d["target"]=(d.future_7_14d_cases>d.target_threshold).astype("float")
    d.loc[d.future_7_14d_cases.isna()|d.target_threshold.isna(),"target"]=float("nan")
    return d
