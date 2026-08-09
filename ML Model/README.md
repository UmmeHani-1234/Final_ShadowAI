# ShadowDoctor AI — local ML intelligence pipeline

Run `python run_pipeline.py` from this folder, then query `python src/predict.py --disease dengue --location Mumbai`.

This pipeline predicts the probability of **increased disease activity**, not a case count, diagnosis, or confirmed outbreak. The target is positive when actual observations 7--14 days ahead exceed a past-only expanding 75th-percentile baseline. `artifacts/target_validation.csv` records current/future dates, days ahead, and labels.

Features use shifted past observations and models use a chronological 60/20/20 split. The MAD anomaly detector uses a past-only rolling-expanding median baseline and configurable robust-z threshold (default 2.0). Risk is deterministic: HIGH if any high probability/anomaly/regional condition applies, MEDIUM if any medium condition applies, otherwise LOW; thresholds are in `config/risk_config.yaml` and are not clinically validated.

Weather is excluded because its 2024 point-level locations do not share a compatible date/location key with 2025--2026 city-level surveillance. The historical workbook is also excluded: it has sub-city regions but no verified City mapping compatible with the surveillance aggregation. No dedicated hospital-surveillance feed is connected, so `hospital_signal` is `UNAVAILABLE`; admissions are disease-surveillance features only. Regional comparisons require two cities on the same disease/date; coordinates are unavailable for nearby-city calculations. Held-out diagnostic plots are under `artifacts/plots/`; SHAP summary plots are under `artifacts/shap/`.

## Command Center

The command center is artifact-backed: FastAPI reads the existing ML CSV/JSON artifacts and React never reads datasets or model files directly. It does not retrain models.

```powershell
python -m pip install -r backend/requirements.txt
python -m uvicorn backend.app.main:app --reload --port 8000
```

In another terminal:

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

Open `http://localhost:5173`. API documentation is available at `http://localhost:8000/docs`.
