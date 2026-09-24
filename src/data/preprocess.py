"""qSOFA, SOFA-lite, scoring-time imputation helpers.

Challenge: write qsofa_points() tests first (RR 24, SBP 95, altered → 3).
"""

def qsofa_points(row) -> int:
    raise NotImplementedError


def sofa_lite(row) -> float:
    raise NotImplementedError


def impute_for_scoring(row, cfg, *, already_verified: bool):
    """Refuse to run if already_verified is False — or at least warn loudly."""
    raise NotImplementedError
