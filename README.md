---
pretty_name: "AlgeriaBench — how well do AI models know Algeria?"
license: cc-by-4.0
language:
- ar
- fr
- en
size_categories:
- n<1K
task_categories:
- question-answering
tags:
- algeria
- legal
- hse
- benchmark
- arabic
- multilingual
---

# AlgeriaBench v0.1

**How well do AI models know Algeria?** 170 questions on Algerian law, workplace safety (HSE), food safety, finance and tax, HR, commerce, logistics, digital and industry — each asked in **Arabic, French and English** (510 prompts), each with a **reference answer that cites its source** (law, decree, article, standard).

| | |
|---|---|
| Items | 170 (158 with at least one machine-checkable legal identifier, ~2.5 per item) |
| Languages | Arabic · French · English (same question, three languages) |
| Domains | HSE 30 · finance 13 · industry 13 · HACCP 12 · digital 11 · fire safety 11 · commerce 10 · logistics 10 · marketing 10 · HR 10 · AI 9 · web 6 … |
| Source | Verified research dossiers behind TKAWEN's 66 training programmes — every fact read in its primary text (e.g. Loi 04-02, Loi 09-03, the 2017 finance law, ISO standards) |

## Metric
**Reference recall** — the share of the reference answer's legal identifiers (law numbers such as `04-02`, article numbers, ISO/NA standards) that the model's answer cites. Objective, language-independent, no judge needed. A model that answers "in general…" without the right text scores 0 on that item.

Run it on any model: `python eval.py --provider openai --model <id> --lang all` (OpenAI-compatible endpoints, including the Hugging Face router and local servers) or `--provider anthropic`. Keys come from the runner's own environment.

## Limits (read before quoting a score)
- v0.1 measures **citation of the right source**, not full legal reasoning; an optional judge pass is planned.
- Laws change: each reference reflects the text **as read** (the original 2004 text for Loi 04-02, the 2017 finance law for VAT rates…). A newer amendment can make a model "right" where we score it wrong — report it and we will version the item.
- Not legal advice.

## Citation
TKAWEN (2026). *AlgeriaBench v0.1: Algerian legal and technical knowledge in Arabic, French and English.* https://huggingface.co/datasets/tkawen/algeriabench

Publisher: **TKAWEN** (Annaba, Algeria) · https://tkawen.com
