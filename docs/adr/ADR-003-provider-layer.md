# ADR-003 — Provider abstraction with automatic key discovery and rotation

**Status:** Accepted · **Date:** 2026-08-05 · **Owner:** Runtime Engineer

## Context
Hard requirement: **adding an API key must never require a code change.** Free-tier quotas are the single largest
threat to a live demo.

Verified against Google's live documentation on 2026-08-05, and it materially changed this decision:
- The models catalogue lists `gemini-3.5-flash`, `gemini-3.1-flash-lite`, `gemini-2.5-flash`,
  `gemini-2.5-flash-lite`, `gemini-2.5-pro`.
- The structured-output and quickstart pages show a **different** model ID (`gemini-3.6-flash`) and a **changed call
  surface**: `client.interactions.create(...)` in place of `client.models.generate_content(...)`.
- Several 2.0-era models are already shut down.

Google's own documentation currently disagrees with itself. Any model ID or SDK call written into business logic is
a time bomb.

## Decision
Three layers:

```
runtime stage → ProviderManager → GeminiProvider → google-genai
                     ↓
                  KeyPool
```

1. **`LLMProvider` port** — `complete(messages, schema, tier) -> Completion`. Business logic depends only on this.
2. **`KeyPool`** — discovers keys from the environment by regex `^(?P<provider>[A-Z0-9]+)_API_KEY(_(?P<index>\d+))?$`.
   No key count is configured anywhere. Round-robin over healthy keys; states `healthy → degraded → cooling →
   disabled` with exponential capped cooldown and automatic recovery. `401/403` disables a key permanently and logs
   loudly at startup, because a typo in `.env` must be obvious rather than silent.
3. **`ProviderManager`** — model chains from `.env` per tier (`fast`, `balanced`). On startup it calls
   `client.models.list()` and intersects the configured chain with what is actually reachable, dropping unreachable
   models with a warning and starting anyway.

Fallback: next key → next key → next model in tier → next tier → typed `ProviderError`.
**`providers/gemini.py` is the only file in the repository permitted to import `google.genai`** — enforced by
`verify.py`.

## Alternatives considered

| Option | Why rejected |
|---|---|
| Call Gemini directly from the runtime | Violates provider independence; an SDK change would touch every stage. |
| LiteLLM / LangChain provider abstraction | A dependency, its config model, and its failure modes to get key rotation we would still have to write ourselves. Our surface is one method. |
| Fixed list of `GEMINI_API_KEY_1..5` | Hardcodes a limit. Explicitly forbidden by the brief and by rule 5 in `CLAUDE.md`. |
| Fail fast on an unreachable model | The app would refuse to start whenever Google renames something. Degrading the chain is strictly better. |
| Trust documented model IDs | Empirically unsafe — see Context. |

## Trade-offs
- **Gain:** adding key #47 is one `.env` line and a restart. Adding a provider is one file plus a prefix.
- **Gain:** an SDK breaking change has a blast radius of exactly one file.
- **Gain:** the demo survives a key hitting quota mid-run, invisibly to the user.
- **Cost:** ~200 lines of pool logic. Justified — this is the code most likely to be exercised by a hostile demo
  environment, and it is the subsystem with the highest-value test suite in the repo.

## Consequences
- `PRAXIS_MODEL_FAST` and `PRAXIS_MODEL_BALANCED` are comma-separated chains in `.env`. No model ID appears in code.
- `GET /system/providers` exposes key **index and health only** — never values — and returns 404 unless
  `PRAXIS_DEBUG=true`.
- Rotation, cooldown, quota classification, fallback, and recovery are unit-tested against a fake transport in P3,
  at the moment they are written.

## Future
Adding OpenAI or Anthropic: implement `LLMProvider`, register the prefix (`OPENAI_API_KEY_*`), add a model chain to
`.env`. Zero changes to runtime code.
