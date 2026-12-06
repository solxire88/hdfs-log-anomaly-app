from pydantic import BaseModel, Field, field_validator


class PredictRequest(BaseModel):
    lines: list[str] = Field(
        ...,
        min_length=1,
        max_length=5000,
        description="Raw log lines to score.",
    )

    @field_validator("lines")
    @classmethod
    def require_non_empty_lines(cls, value: list[str]) -> list[str]:
        lines = [line.strip() for line in value if line.strip()]
        if not lines:
            raise ValueError("At least one non-empty log line is required")
        return lines


class Prediction(BaseModel):
    is_anomaly: bool
    score: float = Field(ge=0, le=1)
    model: str
    reasons: list[str]


class Health(BaseModel):
    status: str
    model: str
