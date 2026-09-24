"""mock | openai | ollama | huggingface. Missing key → mock."""

def complete(prompt: str, cfg, *, system: str | None = None) -> str:
    raise NotImplementedError
