<<<<<<< HEAD
"""Week 7 checks: the architecture order is fixed, and agents still do not run."""
=======

"""Test the Week 7 CDSS agent architecture."""
>>>>>>> origin/main

from src.agents.architecture import NODE_ORDER, ROLES, message_keys
from src.agents.graph import NODE_ORDER as GRAPH_ORDER


def test_verification_precedes_preprocessing():
    assert GRAPH_ORDER == NODE_ORDER
<<<<<<< HEAD
=======

>>>>>>> origin/main
    assert NODE_ORDER.index("data_verification") < NODE_ORDER.index("preprocessing")


def test_eight_roles_and_syllabus_four():
    assert len(NODE_ORDER) == 8
<<<<<<< HEAD
    syllabus = [name for name in NODE_ORDER if ROLES[name]["syllabus"]]
=======

    syllabus = [
        name for name in NODE_ORDER
        if ROLES[name]["syllabus"]
    ]

>>>>>>> origin/main
    assert syllabus == [
        "data_verification",
        "risk_scoring",
        "escalation",
        "explanation_audit",
    ]


def test_week7_postgres_is_the_only_architecture():
    from src.utils.config import load_config
    from src.data.postgres_store import require_week7_config, PATIENT_COLUMNS

    cfg = load_config()
<<<<<<< HEAD
    require_week7_config(cfg)
=======

    require_week7_config(cfg)

>>>>>>> origin/main
    assert cfg["data"]["use_mimic_demo"] is False
    assert cfg["postgres"]["cdss_schema"] == "cdss"
    assert cfg["postgres"]["dbname"]
    assert "patient_id" in PATIENT_COLUMNS
<<<<<<< HEAD
    try:
        require_week7_config({"data": {"use_full_mimic": True, "use_mimic_demo": True}})
=======

    try:
        require_week7_config({
            "data": {
                "use_full_mimic": True,
                "use_mimic_demo": True
            }
        })
>>>>>>> origin/main
    except RuntimeError as exc:
        assert "demo" in str(exc).lower()
    else:
        raise AssertionError("demo flag must be rejected")


def test_escalation_owns_route_and_audit_is_last():
    assert "escalation" in ROLES["escalation"]["writes"]
    assert NODE_ORDER[-1] == "explanation_audit"
    assert "audit" in message_keys()
