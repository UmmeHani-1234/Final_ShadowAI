from __future__ import annotations
from pathlib import Path
import logging
import pandas as pd
LOG = logging.getLogger(__name__)
DISEASE_FILES = {"dengue": "dengue_1000_records.csv", "chikungunya": "chikungunya_1000_records.csv", "influenza": "influenza_1000_records.csv"}
def _week(v): return pd.to_datetime(v.astype(str).str.replace(r"(\d{4})-W(\d{2})", r"\1-W\2-1", regex=True), format="%G-W%V-%u", errors="coerce")
def load_surveillance(root: str | Path = ".") -> tuple[pd.DataFrame, dict]:
    root=Path(root); frames=[]; quality={"removed_invalid_dates":0,"removed_negative_counts":0,"duplicate_keys":0,"limitations":[]}
    for disease, filename in DISEASE_FILES.items():
        p=root/filename
        if not p.exists(): quality["limitations"].append(f"Missing {filename}"); continue
        raw=pd.read_csv(p); df=pd.DataFrame({"date":_week(raw["Date/week"]),"location":raw["City"].astype(str).str.strip(),"district":raw["District"].astype(str).str.strip(),"disease":raw["Disease"].astype(str).str.lower(),"cases":pd.to_numeric(raw["Confirmed cases"],errors="coerce"),"admissions":pd.to_numeric(raw["Hospital admissions"],errors="coerce"),"suspected_cases":pd.to_numeric(raw["Suspected cases"],errors="coerce")})
        before=len(df); df=df.dropna(subset=["date","location","disease","cases"]); quality["removed_invalid_dates"]+=before-len(df)
        bad=(df[["cases","admissions","suspected_cases"]]<0).any(axis=1); quality["removed_negative_counts"]+=int(bad.sum()); df=df[~bad]
        frames.append(df)
    if not frames: raise FileNotFoundError("No disease surveillance CSV files were found.")
    obs=pd.concat(frames,ignore_index=True).groupby(["date","location","district","disease"],as_index=False)[["cases","admissions","suspected_cases"]].sum()
    quality["duplicate_keys"] = int(len(pd.concat(frames))-len(obs)); return obs.sort_values(["disease","location","date"]),quality
def load_population(root: str | Path = ".") -> pd.DataFrame:
    p=Path(root)/"census2011.csv"
    if not p.exists(): return pd.DataFrame(columns=["location","population"])
    d=pd.read_csv(p); d["population"]=pd.to_numeric(d["Population"].str.replace(",",""),errors="coerce")
    return d.rename(columns={"District":"location"})[["location","population"]]
