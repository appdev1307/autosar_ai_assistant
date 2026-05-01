# System Architecture

## Component Diagram

```mermaid
graph TB
    Client(["HTTP Client<br/>(curl / Swagger UI)"])

    subgraph FastAPI["app.py — FastAPI Server"]
        EP_health["GET /"]
        EP_ask["POST /ask<br/>{query, chipset?}"]
    end

    subgraph Agent["agents/agent.py — Agent"]
        CD["Chipset Detection<br/>(keyword matching)"]
        TR["Tool Router<br/>(keyword matching)"]
        PB["Prompt Builder"]
    end

    subgraph RAG["rag/ — Retrieval Pipeline"]
        EM["embeddings.py<br/>sentence-transformers<br/>all-MiniLM-L6-v2"]
        RT["retriever.py<br/>cosine similarity<br/>numpy dot product"]
        IN["ingest.py<br/>offline build"]
        VDB[("vector.pkl<br/>embeddings + docs")]
    end

    subgraph Tools["tools/"]
        AT["autosar_tool.py<br/>SWC Code Generator"]
        CT["chipset_tool.py<br/>Hardware Specs"]
        VT["vehicle_tool.py<br/>Diagnostics"]
    end

    subgraph LLM["llm/client.py — LLM Abstraction"]
        ANT["Anthropic Claude<br/>(cloud)"]
        OLL["Ollama + Qwen<br/>(local)"]
    end

    subgraph Data["data/ — Knowledge Base"]
        DA["autosar/<br/>7 BSW/RTE/MCAL files"]
        DC["chipsets/<br/>5 MCU family files"]
    end

    Client -->|HTTP POST| EP_ask
    EP_ask --> Agent
    Agent --> CD
    CD --> TR
    TR --> AT & CT & VT
    Agent --> RT
    RT --> EM
    RT --> VDB
    Agent --> PB
    PB -->|prompt| LLM
    LLM --> ANT & OLL

    IN --> Data
    IN --> EM
    IN --> VDB
```

## Request Flow Summary

| Step | Module | Action |
|------|--------|--------|
| 1 | `app.py` | Receives POST /ask, validates request |
| 2 | `agents/agent.py` | Detects chipset from query keywords |
| 3 | `rag/retriever.py` | Embeds query, finds top-5 similar chunks |
| 4 | `agents/agent.py` | Routes query to appropriate tool |
| 5 | `tools/` | Executes selected tool, returns structured output |
| 6 | `agents/agent.py` | Builds prompt: context + tool output + query |
| 7 | `llm/client.py` | Calls Anthropic or Ollama, returns answer |
| 8 | `app.py` | Returns JSON response to client |

## Layer Responsibilities

```
┌─────────────────────────────────────┐
│  Interface Layer  (app.py)          │  HTTP, request validation, routing
├─────────────────────────────────────┤
│  Agent Layer      (agents/)         │  Orchestration, chipset detection, tool routing
├──────────────┬──────────────────────┤
│  RAG Layer   │  Tool Layer          │  Retrieval / Code gen / Specs / Diagnostics
│  (rag/)      │  (tools/)            │
├──────────────┴──────────────────────┤
│  LLM Layer        (llm/)            │  Anthropic / Ollama abstraction
├─────────────────────────────────────┤
│  Data Layer       (data/)           │  Static knowledge base (.txt files)
└─────────────────────────────────────┘
```
