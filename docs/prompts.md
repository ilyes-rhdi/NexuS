# Prompt Design Notes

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

## Voice workflow notes

- Speech-to-text and text-to-speech providers must sit behind adapters.
- Mock adapters should be deterministic and clearly labeled.
- Audio-ready transforms should favor concise, spoken-language output.

