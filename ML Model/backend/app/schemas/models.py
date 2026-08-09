from __future__ import annotations
from pydantic import BaseModel
from typing import Any
class HealthResponse(BaseModel): status:str; mode:str
class ErrorResponse(BaseModel): detail:str
class RiskResponse(BaseModel): disease:str; location:str; date:str; prediction_probability:float; risk_level:str; anomaly_status:str; regional_signal:str; hospital_signal:str
class GenericResponse(BaseModel): data:dict[str,Any]
