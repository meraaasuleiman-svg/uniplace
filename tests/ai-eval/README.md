# AI Assistant evaluation

Scripts and raw model outputs of your AI Assistant tests, one file per run, with the prompt version, model,
settings and time. The evaluation letters are in `ai-eval/` at the root of the repository. Never commit an API key:
read it from an environment variable.

## Simulated Assistant evaluation

From `portal` on JDK 17, run `bash ./mvnw -B -Dtest=SimulatedAssistantEvaluationTest test`.
The test uses L01–L03 from the versioned corpus, three fresh simulated-provider runs per letter, and writes
`portal/target/simulated-assistant-eval.json`. The recorded baseline is in
[`tests/evidence/final-report/simulated-assistant-eval.json`](../evidence/final-report/simulated-assistant-eval.json).
See the final report validation notes for what was measured and which real-provider checks remain outside this run.
