"""TreeExplainer / LinearExplainer / impurity fallback + plain_language()."""

def explain(bundle, x_row, cfg) -> dict:
    raise NotImplementedError


def plain_language(explanation: dict, state: dict) -> str:
    raise NotImplementedError
