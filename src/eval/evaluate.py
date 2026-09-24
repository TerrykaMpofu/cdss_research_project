"""Layer A (models) and Layer B (agents). Acute vs chronic tables.

See docs/guides/evaluation_acute_vs_chronic.md.
"""

def evaluate_models(patients, bundles, cfg) -> dict:
    raise NotImplementedError


def evaluate_agents(patients, cfg, bundles=None, n: int = 80) -> dict:
    raise NotImplementedError


def subgroup_table(patients, bundles, cfg, by="hospital_id"):
    raise NotImplementedError


def ablation_summary(cfg) -> dict:
    """Include official NODE_ORDER vs swapped verify/impute for H1."""
    raise NotImplementedError
