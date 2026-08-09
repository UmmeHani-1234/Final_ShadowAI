from __future__ import annotations
import numpy as np
import pandas as pd
def make_features(observations: pd.DataFrame, population: pd.DataFrame) -> tuple[pd.DataFrame,list[str]]:
    d=observations.sort_values(["disease","location","date"]).copy(); g=d.groupby(["disease","location"],group_keys=False)
    for w in (7,14):
        # Weekly observations: prior 1/2 reporting weeks, shifted so no contemporaneous outcome leak.
        d[f"cases_{w}d_avg"]=g["cases"].transform(lambda s:s.shift(1).rolling(w//7,min_periods=1).mean())
        d[f"case_growth_{w}d"]=d["cases"]/d[f"cases_{w}d_avg"].replace(0,np.nan)-1
        d[f"admission_growth_{w}d"]=d["admissions"]/g["admissions"].transform(lambda s:s.shift(1).rolling(w//7,min_periods=1).mean()).replace(0,np.nan)-1
    d["historical_baseline"]=g["cases"].transform(lambda s:s.shift(1).expanding(min_periods=3).median())
    d["baseline_deviation"]=(d["cases"]-d["historical_baseline"])/d["historical_baseline"].replace(0,np.nan)
    d["week_of_year"]=d.date.dt.isocalendar().week.astype(float); d["week_sin"]=np.sin(2*np.pi*d.week_of_year/52); d["week_cos"]=np.cos(2*np.pi*d.week_of_year/52)
    # Census has districts, which may not align with city labels; only exact joins are used.
    d=d.merge(population,on="location",how="left"); d["population_normalized_cases"]=d.cases/d.population.replace(0,np.nan)*100000
    # Only retain optional census features when mapping coverage is broad enough.
    # Otherwise their missingness would discard unmatched cities (e.g., Mumbai vs. a census district label).
    candidates=["cases_7d_avg","cases_14d_avg","case_growth_7d","case_growth_14d","admission_growth_7d","admission_growth_14d","historical_baseline","baseline_deviation","week_sin","week_cos","population","population_normalized_cases"]
    features=[c for c in candidates if d[c].notna().mean() >= .80]
    return d,features
