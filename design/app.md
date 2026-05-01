# FastAPI App Design

## Responsibility

`app.py` is the entry point. It defines the HTTP interface, validates requests via Pydantic, and delegates all logic to the agent. It has no business logic of its own.

## API Class Diagram

```mermaid
classDiagram
    class Query {
        +query: str
        +chipset: Optional[str]
    }

    class HealthResponse {
        +status: str
        +supported_chipsets: list
    }

    class FastAPI_App {
        +GET /(root) HealthResponse
        +POST /ask(Query) dict
    }

    class run_agent {
        <<function>>
        +run_agent(query, chipset) dict
    }

    FastAPI_App --> Query : validates input
    FastAPI_App --> HealthResponse : returns on GET /
    FastAPI_App --> run_agent : delegates POST /ask
```

## Request / Response Schema

### GET /

```json
{
  "status": "AUTOSAR AI Assistant running",
  "supported_chipsets": ["aurix", "s32k", "rh850", "spc58", "tms570"]
}
```

### POST /ask — Request

```json
{
  "query":   "Generate battery monitor SWC for AURIX TC3xx",
  "chipset": "aurix"
}
```

`chipset` is optional. When omitted, the agent detects it from query keywords.

### POST /ask — Response

```json
{
  "query":       "Generate battery monitor SWC for AURIX TC3xx",
  "chipset":     "aurix",
  "tool":        "swc_generator",
  "tool_output": "/* AUTOSAR SWC: BatteryMonitor\n * Target: Infineon AURIX TC3xx ... */",
  "answer":      "The generated SWC uses EVADC kernel 0 for ADC ..."
}
```

| Field | Type | Description |
|-------|------|-------------|
| `query` | str | Echo of the input query |
| `chipset` | str | Detected or provided chipset key (`generic` if none) |
| `tool` | str | Tool used: `swc_generator`, `chipset_info`, `vehicle_diagnostics`, or `none` |
| `tool_output` | str | Raw output from the selected tool |
| `answer` | str | LLM-generated answer grounded in RAG context + tool output |

## Sequence Diagram

```mermaid
sequenceDiagram
    participant C as HTTP Client
    participant F as FastAPI (app.py)
    participant P as Pydantic
    participant A as agent.py

    C->>F: POST /ask (JSON body)
    F->>P: validate body → Query model
    alt validation fails
        P-->>F: ValidationError
        F-->>C: HTTP 422 Unprocessable Entity
    else validation passes
        P-->>F: Query(query=..., chipset=...)
        F->>A: run_agent(query, chipset)
        A-->>F: {query, chipset, tool, tool_output, answer}
        F-->>C: HTTP 200 JSON
    end
```

## Running the Server

```bash
# Development (auto-reload on file changes)
uvicorn app:app --reload

# Custom port
uvicorn app:app --port 8001 --reload

# Production (multiple workers)
uvicorn app:app --workers 4 --host 0.0.0.0 --port 8000
```

## Interactive Docs

FastAPI auto-generates API documentation from the Pydantic schemas:

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc:       http://127.0.0.1:8000/redoc
