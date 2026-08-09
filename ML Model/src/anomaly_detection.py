from __future__ import annotations
import numpy as np
import pandas as pd
def _past_statistics(values: pd.Series, minimum: int) -> pd.DataFrame:
    """Expanding robust statistics calculated strictly before each current row."""
    baseline, mad = [], []
    array=values.to_numpy(dtype=float)
    for i in range(len(array)):
        history=array[:i]
        if len(history)<minimum:
            baseline.append(np.nan); mad.append(np.nan)
        else:
            med=float(np.median(history)); baseline.append(med); mad.append(float(np.median(np.abs(history-med))))
    return pd.DataFrame({"anomaly_baseline":baseline,"anomaly_mad":mad},index=values.index)
def detect_anomalies(d:pd.DataFrame, config:dict)->pd.DataFrame:
    x=d.sort_values(["disease","location","date"]).copy(); g=x.groupby(["disease","location"],group_keys=False)
    minimum=config["anomaly_min_history"]
    stats=g["cases"].apply(lambda s:_past_statistics(s,minimum),include_groups=False)
    # groupby/apply retains each original row index as the final MultiIndex level.
    stats.index=stats.index.get_level_values(-1)
    x[["anomaly_baseline","anomaly_mad"]]=stats.reindex(x.index)
    x["anomaly_score"]=0.6745*(x.cases-x.anomaly_baseline)/x.anomaly_mad.replace(0,np.nan)
    x["anomaly_status"]=np.where(x.anomaly_score.isna(),"UNAVAILABLE",np.where(x.anomaly_score>=config["anomaly_z_threshold"],"ANOMALOUS","NORMAL"))
    return x
