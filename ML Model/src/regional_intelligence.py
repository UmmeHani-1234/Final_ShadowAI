from __future__ import annotations
import pandas as pd
import numpy as np
def regional_signals(d:pd.DataFrame)->pd.DataFrame:
    x=d.copy(); x["regional_average_growth"]=x.groupby(["disease","date"])["case_growth_7d"].transform("median")
    x["regional_growth_rank_pct"]=x.groupby(["disease","date"])["case_growth_7d"].rank(pct=True)
    coverage=x.groupby(["disease","date"])["location"].transform("nunique")
    x["regional_signal"]=np.where(coverage<2,"UNAVAILABLE",np.where(x.regional_growth_rank_pct>=.8,"HIGH",np.where(x.regional_growth_rank_pct>=.6,"MEDIUM","LOW")))
    x["regional_city_coverage"]=coverage
    population_coverage=x.groupby(["disease","date"])["population_normalized_cases"].transform(lambda s:s.notna().mean())
    x["regional_population_comparison"]=np.where(population_coverage>=.8,"AVAILABLE","UNAVAILABLE")
    x["nearby_comparison"]= "UNAVAILABLE_NO_COORDINATES"
    return x
