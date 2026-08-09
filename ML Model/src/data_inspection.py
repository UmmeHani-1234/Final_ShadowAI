from __future__ import annotations
import json
from pathlib import Path
import pandas as pd

def inspect_workspace(data_dir: str | Path = ".", output: str | Path = "artifacts/dataset_report.json") -> dict:
    report = {}
    for path in sorted(Path(data_dir).glob("*")):
        if path.suffix.lower() not in {".csv", ".xlsx", ".xls"}: continue
        try:
            df = pd.read_excel(path) if path.suffix.lower() in {".xlsx", ".xls"} else pd.read_csv(path)
            dates = {}
            for col in df.columns:
                if "date" in col.lower() or "week" in col.lower():
                    parsed = pd.to_datetime(df[col].astype(str).str.replace(r"(\d{4})-W(\d{2})", r"\1-W\2-1", regex=True), errors="coerce", format="%G-W%V-%u")
                    if parsed.notna().any(): dates[col] = {"min": str(parsed.min().date()), "max": str(parsed.max().date()), "invalid": int(parsed.isna().sum())}
            report[path.name] = {"rows": len(df), "columns": list(df.columns), "dtypes": {k: str(v) for k,v in df.dtypes.items()}, "missing": df.isna().sum().astype(int).to_dict(), "duplicate_rows": int(df.duplicated().sum()), "date_ranges": dates,
                "unique_diseases": sorted(df[[c for c in df.columns if c.lower()=="disease"][0]].dropna().astype(str).unique().tolist()) if any(c.lower()=="disease" for c in df.columns) else [],
                "unique_locations": sorted(pd.unique(pd.concat([df[c].astype(str) for c in df.columns if c.lower() in {"city","district","region","location"}])).tolist())[:100]}
        except Exception as exc: report[path.name] = {"error": str(exc)}
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    Path(output).write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report
