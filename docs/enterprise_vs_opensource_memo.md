# Enterprise vs open-source agentic AI — memo scaffold (1 page when finished)

**Status:** scaffold. You write the finished page. Do **not** implement Copilot Studio, Bedrock Agents, Vertex Agent Builder, or OpenAI Assistants.

**Due conceptually:** Week 11 (syllabus). Submit in the GitHub repo as this file, rewritten.

## Your open-source build (fill)

- Orchestrator:
- LLM:
- UI:
- Data:
- Where it runs (Colab / laptop):

## Comparison table (fill every cell)

| Axis | This repo (LangGraph / Crew-style + Gradio) | Microsoft Copilot Studio / Azure AI Foundry | AWS Bedrock Agents | Google Vertex AI Agent Builder | OpenAI Agents / Assistants |
|---|---|---|---|---|---|
| Student / prototype cost | | | | | |
| HIPAA / BAA available? | No (prototype) | | | | |
| Custom graph vs vendor lock-in | | | | | |
| EHR / FHIR integration path | You would add later (Bennett 2023) | | | | |
| Audit / change-control | JSONL you own | | | | |
| Accessibility for SAT5141 | | | | | |

## ROI and integration parameters (fill)

| Parameter | Open-source build | Enterprise platform you contrast |
|---|---|---|
| License / seat cost (Year 1) | | |
| LLM token budget for 10k explanations | | |
| Engineer time to add a new tool | | |
| BAA / HIPAA available | No (prototype) | |
| EHR / FHIR write-back | Not implemented | |
| Other apps you could integrate (portal, paging, audit warehouse) | | |
| Lock-in if you leave the vendor | Low (your JSONL + YAML) | |

## Required discussion prompts

1. Which axis would stop a hospital from deploying *this* Colab demo even if AUROC looked strong?
2. What does “ROI” mean if the agent mostly **holds** cases for humans (high human-review rate)?
3. Cite FDA 2025 AI/SaMD draft in one sentence: lifecycle vs a semester notebook.
4. Cite Cherecheș 2026: validation gap.

## Challenge

Write exactly **350–500 words** plus the table. Graders should be able to read this without opening the paper.
