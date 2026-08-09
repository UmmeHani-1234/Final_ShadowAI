from __future__ import annotations
import json
from pathlib import Path
import joblib, numpy as np
from xgboost import XGBClassifier
from src.evaluate_models import evaluate_model
def chronological_split(d):
    dates=np.sort(d.date.unique()); n=len(dates); a=max(1,int(n*.6)); b=max(a+1,int(n*.8)); return d[d.date<=dates[a-1]],d[(d.date>dates[a-1])&(d.date<=dates[b-1])],d[d.date>dates[b-1]]
def train_one(d, features, disease, config, models_dir="models"):
    d=d.dropna(subset=features+["target"]).copy(); tr,va,te=chronological_split(d)
    if min(len(tr),len(va),len(te))<5 or tr.target.nunique()<2: return None,{"status":"skipped","reason":"Insufficient chronological rows or class diversity","rows":len(d)}
    # Imputation values originate only from training data.
    med=tr[features].median(); Xtr=tr[features].replace([np.inf,-np.inf],np.nan).fillna(med); Xva=va[features].replace([np.inf,-np.inf],np.nan).fillna(med); Xte=te[features].replace([np.inf,-np.inf],np.nan).fillna(med)
    ratio=(tr.target==0).sum()/max((tr.target==1).sum(),1)
    model=XGBClassifier(n_estimators=120,max_depth=3,learning_rate=.04,subsample=.8,colsample_bytree=.8,min_child_weight=3,reg_lambda=2,eval_metric="logloss",random_state=config["random_seed"],scale_pos_weight=ratio,n_jobs=1)
    model.fit(Xtr,tr.target.astype(int),eval_set=[(Xva,va.target.astype(int))],verbose=False)
    prob=model.predict_proba(Xte)[:,1]
    metric={"status":"trained","rows":len(d),"class_distribution":d.target.value_counts().astype(int).to_dict(),"date_ranges":{"train":[str(tr.date.min().date()),str(tr.date.max().date())],"validation":[str(va.date.min().date()),str(va.date.max().date())],"test":[str(te.date.min().date()),str(te.date.max().date())]}}
    metric.update(evaluate_model(te.target.astype(int),prob,disease,te.date,features,model))
    Path(models_dir).mkdir(exist_ok=True); joblib.dump({"model":model,"features":features,"imputer":med.to_dict()},Path(models_dir)/f"{disease}_model.pkl")
    # Score only prediction-time rows with a complete feature vector; never use target/future fields.
    allx=d[features].replace([np.inf,-np.inf],np.nan).fillna(med); d["prediction_probability"]=model.predict_proba(allx)[:,1]
    return d,metric
