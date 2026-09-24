"""Case explanation vs clinician chat. Strip bulky arrays (risk.x)."""

def explanation_prompt(state: dict) -> str:
    raise NotImplementedError


def chat_system_prompt() -> str:
    return (
        "You are a teaching CDS assistant. You do not diagnose or prescribe. "
        "Quote escalation.reasons; do not invent medications."
    )
