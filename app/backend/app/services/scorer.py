import math
import re
from dataclasses import dataclass

ERROR_PATTERN = re.compile(
    r"\b(error|exception|fatal|failed|failure|critical|panic|timeout|timed out|refused|unavailable)\b",
    re.IGNORECASE,
)
WARN_PATTERN = re.compile(r"\bwarn(?:ing)?\b", re.IGNORECASE)


@dataclass(frozen=True)
class ScoreResult:
    is_anomaly: bool
    score: float
    reasons: list[str]


class HeuristicScorer:
    """Transparent baseline used until a trained model is wired in.

    This is intentionally simple: it scores error and warning markers, with a
    small length adjustment. Replace this class or its `score` method with a
    model-backed implementation while keeping the same return shape.
    """

    name = "heuristic-v1"

    def score(self, lines: list[str]) -> ScoreResult:
        error_count = sum(1 for line in lines if ERROR_PATTERN.search(line))
        warn_count = sum(1 for line in lines if WARN_PATTERN.search(line))

        signal = (
            error_count * 1.2
            + warn_count * 0.4
            + 0.1 * math.log10(len(lines) + 1)
        )
        score = round(min(0.999, 1 - math.exp(-signal)), 3)

        reasons: list[str] = []
        if error_count:
            reasons.append(f"{error_count} error-like line(s)")
        if warn_count:
            reasons.append(f"{warn_count} warning line(s)")
        if not reasons:
            reasons.append("no error or warning markers")

        return ScoreResult(
            is_anomaly=score >= 0.5,
            score=score,
            reasons=reasons,
        )
