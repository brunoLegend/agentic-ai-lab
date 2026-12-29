# Venture Agent Workspace Instructions

## Project overview

This is a small Python CLI agent that analyzes business ideas with a local Ollama model. The flow is:

`main.py` → `agent.py` (`run_agent`) → Pydantic-validated Ollama tool calls → `tools.py` calculations → JSON session memory in `sessions/`.

- Keep the CLI and Ollama integration in `main.py`/`agent.py` separated from validated financial calculations in `tools.py`.
- Preserve structured `AgentResponse` output: `action` must be `clarify` or `analyze`, and `message` must be a string.
- Use Pydantic 2 APIs (`model_validate`, `model_validate_json`, `model_json_schema`) and strict validation conventions already used in the project.

## Development commands

- Install dependencies: `py -m pip install -r requirements.txt`
- Run the CLI: `py main.py`
- Run pytest suite: `py -m pytest -q`
- Run memory test directly: `py test_memory.py`
- Ollama must be running and the configured model available: `ollama pull gpt-oss:20b`

Run relevant tests after code changes. For Ollama-dependent changes, report that the live model test was not run if Ollama is unavailable.

## Tool and agent conventions

- Register callable tools in `available_tools` by exported function name.
- Tool functions must remain Pydantic `validate_call` functions with explicit, strict argument types.
- Tool errors should be returned to the model as readable tool-result text rather than silently ignored.
- Preserve the 10-iteration tool-call ceiling unless the requested change explicitly alters it.
- When changing `AgentResponse`, update its JSON schema usage and all validation/recovery paths.

## Memory conventions

- Session files belong in `sessions/<session-id>.json`.
- `save_memory` and `load_memory` require an explicit session ID.
- JSON memory should contain serializable Ollama/Pydantic message data.
- Tests must clean up generated session files and avoid shared global session state.

## Known implementation cautions

- Session paths are relative to the process working directory; do not assume `sessions/` is the only valid base path.
- Treat the Ollama service, configured model, tool calls, and structured JSON responses as external/runtime dependencies.
- Be cautious of malformed tool arguments and invalid UUIDs; prefer explicit validation and clear error handling.
- Do not invent market statistics or financial evidence in prompt or response changes.
- Before editing `main.py`, account for existing CLI and save-memory call signatures; validate syntax and tests before considering the change complete.
