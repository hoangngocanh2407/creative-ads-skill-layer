"""Strategy & Angle skill package (TIP-005)."""

from skills.strategy_angle.skill import (
    ANGLE_DIMENSION_WEIGHTS,
    Angle,
    AngleScores,
    Strategy,
    StrategyAngleOutput,
    StrategyAngleSkill,
    compute_weighted_score,
)

__all__ = [
    "StrategyAngleSkill",
    "StrategyAngleOutput",
    "Strategy",
    "Angle",
    "AngleScores",
    "ANGLE_DIMENSION_WEIGHTS",
    "compute_weighted_score",
]
