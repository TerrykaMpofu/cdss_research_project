# LLM development, configuration, and testing

**Figure:** station 5 on `08` / `09`.

LLMs sit **on top of** structured state. They do not pick `escalation.route`.

---

## 1. Steps (do them in this order)

1. **Contract.** `complete(prompt: str, *, system: str | None) -> str`
2. **Mock backend.** Restate `route`, `probability`, and top SHAP labels from JSON. No network.
3. **Prompts.** `src/llm/prompts.py` — case explanation vs multi-turn clinician chat. Strip bulky arrays.
4. **Provider switch.** `config.yaml` `llm.provider` and `LLM_PROVIDER` env. Missing OpenAI key → mock, do not crash.
5. **One live backend** (OpenAI *or* Ollama *or* Hugging Face). Document rate limits in `docs/environment_notes.md`.
6. **Conversation agent.** Bind last case; `max_turns` from YAML.
7. **Tests.** Two-turn memory; fallback; prompt does not include `risk.x`.

---

## 2. What to measure

| Check | Why |
|---|---|
| Fallback count | Teaching robustness |
| Whether mock text contains the route | Grounding |
| Tokens / seconds for 20 live calls (optional) | Liu 2026 honesty |
| Hallucinated meds (spot check 10 live outputs vs treatment JSON) | Safety discussion |

**Challenge.** Does changing `temperature` from 0.2 to 0.8 change *routing*? If yes, you wired the LLM into Escalation — undo that.

---

## 3. Prompt pitfalls

- Do not paste the training matrix.
- Always include: “This is decision support, not a diagnosis.”
- Always include the comparator value.
- Ask the model to quote `escalation.reasons` rather than invent new ones.
