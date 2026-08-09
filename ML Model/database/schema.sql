-- Future PostgreSQL schema. Not executed by the local artifact-backed application.
CREATE TABLE IF NOT EXISTS disease_analysis (
    id BIGSERIAL PRIMARY KEY,
    analysis_date DATE NOT NULL,
    disease TEXT NOT NULL,
    location TEXT NOT NULL,
    prediction_probability DOUBLE PRECISION,
    anomaly_score DOUBLE PRECISION,
    anomaly_status TEXT,
    regional_signal TEXT,
    hospital_signal TEXT,
    risk_level TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (analysis_date, disease, location)
);

CREATE TABLE IF NOT EXISTS shap_contribution (
    id BIGSERIAL PRIMARY KEY,
    analysis_id BIGINT NOT NULL REFERENCES disease_analysis(id) ON DELETE CASCADE,
    feature_name TEXT NOT NULL,
    feature_value DOUBLE PRECISION,
    contribution DOUBLE PRECISION,
    direction TEXT
);
