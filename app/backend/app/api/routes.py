from fastapi import APIRouter, HTTPException

from app.schemas import Health, Prediction, PredictRequest
from app.services.scorer import HeuristicScorer

router = APIRouter()
scorer = HeuristicScorer()


@router.get("/health", response_model=Health)
def health() -> Health:
    return Health(status="ok", model=scorer.name)


@router.post("/predict", response_model=Prediction)
def predict(payload: PredictRequest) -> Prediction:
    if not payload.lines:
        raise HTTPException(status_code=422, detail="At least one log line is required")

    result = scorer.score(payload.lines)
    return Prediction(
        is_anomaly=result.is_anomaly,
        score=result.score,
        model=scorer.name,
        reasons=result.reasons,
    )
