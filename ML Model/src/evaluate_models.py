"""Chronological held-out evaluation and non-misleading diagnostic plots."""
from __future__ import annotations
from pathlib import Path
import matplotlib.pyplot as plt
from sklearn.metrics import (roc_auc_score, average_precision_score, accuracy_score,
    precision_score, recall_score, f1_score, confusion_matrix, RocCurveDisplay,
    PrecisionRecallDisplay, ConfusionMatrixDisplay)

def evaluate_model(y_true, probability, disease, dates, feature_names, model, output_dir="artifacts/plots"):
    out=Path(output_dir); out.mkdir(parents=True,exist_ok=True); prediction=(probability>=.5).astype(int)
    metric={"sample_count":int(len(y_true)),"positive_count":int((y_true==1).sum()),"negative_count":int((y_true==0).sum()),
            "roc_auc":float(roc_auc_score(y_true,probability)) if y_true.nunique()>1 else None,
            "pr_auc":float(average_precision_score(y_true,probability)) if y_true.nunique()>1 else None,
            "accuracy":float(accuracy_score(y_true,prediction)),"precision":float(precision_score(y_true,prediction,zero_division=0)),
            "recall":float(recall_score(y_true,prediction,zero_division=0)),"f1":float(f1_score(y_true,prediction,zero_division=0)),
            "confusion_matrix":confusion_matrix(y_true,prediction).tolist()}
    fig,ax=plt.subplots(); ConfusionMatrixDisplay.from_predictions(y_true,prediction,ax=ax); ax.set_title(f"{disease.title()} held-out confusion matrix"); fig.savefig(out/f"{disease}_confusion_matrix.png",bbox_inches="tight"); plt.close(fig)
    if y_true.nunique()>1:
        fig,ax=plt.subplots(); RocCurveDisplay.from_predictions(y_true,probability,ax=ax); ax.set_title(f"{disease.title()} chronological test ROC"); fig.savefig(out/f"{disease}_roc.png",bbox_inches="tight"); plt.close(fig)
        fig,ax=plt.subplots(); PrecisionRecallDisplay.from_predictions(y_true,probability,ax=ax); ax.set_title(f"{disease.title()} chronological test precision-recall"); fig.savefig(out/f"{disease}_pr.png",bbox_inches="tight"); plt.close(fig)
    fig,ax=plt.subplots(figsize=(7,4)); importance=model.feature_importances_; order=importance.argsort(); ax.barh([feature_names[i] for i in order],importance[order]); ax.set_title(f"{disease.title()} XGBoost feature importance"); fig.savefig(out/f"{disease}_feature_importance.png",bbox_inches="tight"); plt.close(fig)
    return metric
