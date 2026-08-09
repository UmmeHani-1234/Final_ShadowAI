from __future__ import annotations
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
def shap_explanations(model_bundle, frame:pd.DataFrame, top_n=3):
    try:
        import shap
        f=model_bundle["features"]; X=frame[f].fillna(pd.Series(model_bundle["imputer"])); vals=shap.TreeExplainer(model_bundle["model"]).shap_values(X)
        out=[]
        for i,row in enumerate(vals):
            inds=sorted(range(len(f)),key=lambda j:abs(row[j]),reverse=True)[:top_n]
            out.append([{ "feature":f[j],"value":float(X.iloc[i,j]),"contribution":float(row[j]),"direction":"increases risk" if row[j]>0 else "decreases risk"} for j in inds])
        plot_dir=Path("artifacts/shap"); plot_dir.mkdir(parents=True,exist_ok=True)
        plt.figure(); shap.summary_plot(vals, X, plot_type="bar", show=False); plt.tight_layout(); plt.savefig(plot_dir/f"{frame.disease.iloc[0]}_summary.png",bbox_inches="tight"); plt.close()
        return out
    except Exception as exc: return [[{"status":"unavailable","reason":str(exc)}] for _ in range(len(frame))]
