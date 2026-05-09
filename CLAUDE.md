# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Running the App

**Local (requires Ollama running separately):**
```
streamlit run app.py
```

**Docker (includes Ollama + pulls `gemma3:4b` automatically):**
```
docker-compose up --build
```

The Streamlit app runs on port 80 in Docker, or the default port 8501 locally. Ollama must be reachable at `http://localhost:11434` locally, or `http://ollama:11434` inside Docker (set via `OLLAMA_BASE_URL`).

## Architecture

This is a Streamlit chatbot for Garden Room Hostel (Bangkok). The LLM backend is a local Ollama model (`gemma3:4b`), orchestrated via a LangChain ReAct agent.

**Data flow:**
```
app.py  →  utilities/agent.py  →  utilities/function.py  →  utilities/llm.py
                                           ↓
                               assets/Gardenroom_Reviews_*.xlsx
```

- **`app.py`** — Streamlit UI. Manages chat history in `st.session_state.messages`. Calls `generate_response_stream()` and renders tokens via `st.write_stream()`.
- **`utilities/agent.py`** — Creates the LangChain ReAct agent with `ConversationBufferWindowMemory` (last 5 turns). Defines 5 tools (`function_1`–`function_5`) with `return_direct=True`. The agent prompt names the assistant "Jarvis".
- **`utilities/function.py`** — `ChainFunction` class containing the 5 tool implementations. At module load time, all review Excel files (`assets/Gardenroom_Reviews_YYYY.xlsx`) are concatenated into a single `df`. `function_2` samples 5 rows from `df` as context for review questions.
- **`utilities/llm.py`** — `LLMService` wraps Ollama. `ollama_stream()` calls the native `ollama` Python library for token streaming; `invoke()` uses the LangChain `ChatOllama` wrapper for non-streaming use.

**Tool routing (agent decides which to call):**
| Tool | Purpose |
|---|---|
| `function_1` | General hotel Q&A |
| `function_2` | Customer review analysis (reads Excel data) |
| `function_3` | Social media / platform links |
| `function_4` | Room details, WiFi credentials, parking, Airbnb listings |
| `function_5` | Airport distance / shuttle info |

## Key Notes

- Excel file paths in `utilities/function.py` are **hardcoded absolute Windows paths** — update them if the project moves or runs on a different machine.
- The `llm_runnable` variable at the top of `function.py` is defined before `llm` is assigned, which will cause a `NameError` at import time if evaluated; it is currently unused.
- Streaming in the agent uses `agent_executor.stream()`, which yields the full `output` string in one chunk (not token-by-token). True token streaming happens inside each `ChainFunction` method via `llm.ollama_stream()`.
- Streamlit theme is configured in `.streamlit/config.toml` (dark, earthy green primary).
