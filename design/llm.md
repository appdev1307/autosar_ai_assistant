# LLM Client Design

## Responsibility

`llm/client.py` provides a single `generate(prompt)` function that abstracts the underlying LLM provider. The agent never calls Anthropic or Ollama directly — it always goes through this layer, making it trivial to swap providers.

## Class / Module Diagram

```mermaid
classDiagram
    class config {
        +LLM_PROVIDER: str
        +ANTHROPIC_API_KEY: str
        +ANTHROPIC_MODEL: str
        +OLLAMA_BASE_URL: str
        +OLLAMA_MODEL: str
    }

    class llm_client {
        -anthropic_client: Anthropic
        -ollama_client: Client
        +generate(prompt) str
        -generate_anthropic(prompt) str
        -generate_ollama(prompt) str
    }

    class Anthropic {
        +messages.create(model, max_tokens, messages) Message
    }

    class OllamaClient {
        +generate(model, prompt, stream) dict
    }

    config --> llm_client : read at import
    llm_client --> Anthropic : LLM_PROVIDER == anthropic
    llm_client --> OllamaClient : LLM_PROVIDER == ollama
```

## Provider Selection Flow

```mermaid
flowchart LR
    P([prompt]) --> G["generate(prompt)"]
    G --> ENV{LLM_PROVIDER<br/>env var}
    ENV -->|ollama| OL["generate_ollama()<br/>Client.generate()<br/>model: qwen2:1.5b"]
    ENV -->|anthropic| AN["generate_anthropic()<br/>messages.create()<br/>model: claude-opus-4-1"]
    OL & AN --> R([answer str])
```

## Switching Provider

Only `.env` needs to change — no code modifications:

```
# Cloud (Anthropic)
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-...

# Local (Ollama)
LLM_PROVIDER=ollama
OLLAMA_MODEL=qwen2:1.5b
```

## Provider Comparison

| | Anthropic Claude | Ollama + Qwen |
|--|--|--|
| Model quality | Excellent | Good (size-dependent) |
| Cost | ~$0.003 / request | Free |
| Privacy | Cloud (data sent to Anthropic) | Fully local |
| Latency | 1–3 s | Depends on hardware |
| Internet required | Yes | No |
| Max context | 200K tokens | Model-dependent |
| Best for | Production, complex queries | Development, offline use |

## Error Handling

Both providers catch exceptions and return an error string rather than raising — this keeps the FastAPI response well-formed even if the LLM is unreachable:

```python
except Exception as e:
    return f"Error with Anthropic API: {str(e)}"
    # or
    return f"Error with Ollama: Make sure Ollama is running ..."
```
