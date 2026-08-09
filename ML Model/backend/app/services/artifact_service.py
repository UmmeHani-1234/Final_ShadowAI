from __future__ import annotations
import json
from pathlib import Path
import pandas as pd
from fastapi import HTTPException

ROOT = Path(__file__).resolve().parents[3]
ARTIFACTS = ROOT / "artifacts"

class ArtifactService:
    def _risk(self) -> pd.DataFrame:
        path = ARTIFACTS / "risk_results.csv"
        if not path.exists(): raise HTTPException(503, "ML risk artifacts are unavailable. Run the ML pipeline first.")
        return pd.read_csv(path, parse_dates=["date"])
    def metrics(self) -> dict:
        path=ARTIFACTS/"model_metrics.json"
        if not path.exists(): raise HTTPException(503,"Model metrics are unavailable.")
        return json.loads(path.read_text(encoding="utf-8"))
    def diseases(self) -> list[str]: return sorted(self._risk().disease.dropna().str.lower().unique().tolist())
    def locations(self, disease: str | None = None) -> list[str]:
        d=self._risk();
        if disease: d=d[d.disease.str.lower()==disease.lower()]
        return sorted(d.location.dropna().unique().tolist())
    def current(self, disease: str, location: str) -> pd.Series:
        d=self._risk(); q=d[(d.disease.str.lower()==disease.lower())&(d.location.str.lower()==location.lower())]
        if q.empty:
            if disease.lower() not in self.diseases(): raise HTTPException(404,f"Unsupported disease: {disease}")
            raise HTTPException(404,f"No artifact result for location: {location}")
        return q.sort_values("date").iloc[-1]
    def regional(self,disease: str) -> pd.DataFrame:
        d=self._risk(); q=d[d.disease.str.lower()==disease.lower()]
        if q.empty: raise HTTPException(404,f"Unsupported disease: {disease}")
        # Latest available row per city, not a fabricated common timestamp.
        return q.sort_values("date").groupby("location",as_index=False).tail(1).sort_values("regional_growth_rank_pct",ascending=False)
    def history(self,disease: str,location: str) -> pd.DataFrame:
        d=self._risk(); q=d[(d.disease.str.lower()==disease.lower())&(d.location.str.lower()==location.lower())]
        if q.empty: self.current(disease,location)
        return q.sort_values("date")

artifacts=ArtifactService()
