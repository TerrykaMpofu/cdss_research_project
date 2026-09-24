"""LR, RF, XGBoost (or sklearn GBM fallback)."""

def build_estimator(name: str, cfg):
    raise NotImplementedError("Return an unfitted sklearn-compatible estimator")
