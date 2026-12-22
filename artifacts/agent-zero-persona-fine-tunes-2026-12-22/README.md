# Two Persona Fine-Tunes of Qwen3.5-9B-Base

**Author:** Shafaet Brady Hussain, Independent Researcher, Nottingham, England · [ORCID](https://orcid.org/0009-0003-3420-7544)

**Paper:** "Two Persona Fine-Tunes of Qwen3.5-9B-Base: AI Person Agent Zero for Live Video Assistance and Agent Zero as a General Agent Persona" (22 December 2026)

**Paper file:** [AI-Person-Agent-Zero-and-Agent-Zero-Research-Paper-v2.md](AI-Person-Agent-Zero-and-Agent-Zero-Research-Paper-v2.md)

## Links

- **Paper DOI:** [10.5281/zenodo.25542661](https://doi.org/10.5281/zenodo.25542661) — Zenodo record: https://zenodo.org/records/25542661
- **AI Person Agent Zero (GGUF):** https://huggingface.co/shafire/AI-Person-Agent-Zero-GGUF
- **Agent Zero (GGUF):** https://huggingface.co/shafire/Agent-Zero-GGUF
- **Academia.edu:** https://www.academia.edu/184700756/Two_Persona_Fine_Tunes_of_Qwen3_5_9B_Base_AI_Person_Agent_Zero_for_Live_Video_Assistance_and_Agent_Zero_as_a_General_Agent_Persona
- **Training:** https://sftstudio.pro — Trained with SFT Studio (sftstudio.pro) by RoseG

## Summary

Two persona fine-tunes of Qwen/Qwen3.5-9B-Base, reported with seeds, generation, audit, configuration and receipts. AI Person Agent Zero is the named language model for the AI Person feature of TalkToAi Code: an on-camera assistant that holds live video conversation, reads Motion and finger-count hand commands, checks builds and works alongside the user inside the application. Agent Zero is a general agent persona in the same character family, trained for reasoning, coding assistance, planning and characterful everyday interaction.

- AI Person Agent Zero: 2,014 QA-passed examples (1,813 training / 201 validation), job ft-65250173-7ed0, completed 22 December 2026 17:55 GMT.
- Agent Zero: 2,345 QA-passed examples, 95.5% (2,110 training / 235 validation), job ft-c8de3a1f-4e9c, completed 22 December 2026 18:40 GMT.
- Full fine-tunes (LoRA disabled, 2 epochs, Instruct ChatML). GGUF quantisations Q3_K_M / Q4_K_M / Q5_K_M / Q8_0 are in preparation for the Hugging Face pages.
- No benchmark evaluation has been run yet; the evaluation protocol is specified in the paper.

Trained with SFT Studio (sftstudio.pro) by RoseG.
