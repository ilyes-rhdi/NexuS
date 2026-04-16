# Prompt Design Notes

The current MVP uses placeholder AI behavior behind these boundaries. Prompt and case structure should still remain explicit so the contracts stay stable as the implementation improves later.

## Global rules

- All agents must reinforce that the platform is educational.
- Agents must avoid presenting content as real-patient diagnosis or emergency triage.
- Simulation agents should stay inside their role boundaries.

## Agent roster

- Orchestrator agent: routes or frames help across chat workflows.
- Librarian/study agent: helps summarize and contextualize learning materials.
- Notes agent: rewrites, simplifies, and turns content into study-ready notes.
- Patient simulator agent: role-plays the case realistically and only reveals details when asked.
- Clinical coach agent: evaluates questioning, reasoning, communication, and missed safety concerns.

## Simulation prompt requirements

- Each case definition should include:
  - complaint
  - persona
  - history of present illness
  - associated symptoms
  - red flags
  - expected diagnostic axes
  - common learner mistakes
  - evaluation rubric
- The patient should not volunteer all key details immediately.
- The coach should evaluate process quality, not only the final diagnosis.

## Structured output rules

- Agents should be prompted to return structured JSON whenever the response feeds a typed contract.
- Top-level compatibility fields required by the Go backend must remain stable even when richer nested metadata is added.
- Chat responses should preserve `content` and `disclaimers`.
- Simulation evaluation should preserve the current score and feedback fields while optionally adding coach summary metadata.
- Transform responses should preserve `operation` and `content` while returning versioned transform metadata in the nested result.

## Runtime prompt boundaries

- Orchestrator prompts should focus on routing rationale, the educational frame, and the next best specialized agent when auto-routing is enabled.
- Librarian prompts should produce concise study summaries, simplified explanations, and study bullets from the provided source only.
- Notes prompts should support rewrite, study-note, and audio-ready formats without inventing unsupported case facts.
- Patient prompts should use only the currently allowed disclosed facts from the case state.
- Coach prompts should reinforce that feedback is for reasoning quality, communication, and safety awareness in training.

## Voice workflow notes

- Speech-to-text and text-to-speech providers must sit behind adapters.
- Placeholder adapters should be deterministic and clearly labeled.
- Audio-ready transforms should favor concise, spoken-language output.
