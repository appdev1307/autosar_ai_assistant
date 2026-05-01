# Design Documentation

Architecture and UML diagrams for the AUTOSAR AI Assistant. All diagrams use [Mermaid](https://mermaid.js.org/) and render natively on GitHub and VS Code (with the Markdown Preview Mermaid Support extension).

## Documents

| File | Contents |
|------|----------|
| [architecture.md](architecture.md) | System component diagram, layer responsibilities, request flow summary |
| [agent.md](agent.md) | Agent sequence diagram, chipset detection flowchart, tool routing decision tree, prompt structure |
| [rag.md](rag.md) | Ingest pipeline, query pipeline, chunking strategy, cosine similarity, chipset boosting |
| [llm.md](llm.md) | LLM client class diagram, provider selection flow, Anthropic vs Ollama comparison |
| [data.md](data.md) | Knowledge base structure, chunk metadata schema, source→chipset mapping, index stats |
| [app.md](app.md) | FastAPI class diagram, request/response schemas, sequence diagram, server options |

## High-Level Architecture

```mermaid
graph LR
    C(["Client"]) -->|POST /ask| APP["app.py"]
    APP --> AG["agent.py"]
    AG --> RAG["rag/retriever.py"]
    AG --> TOOLS["tools/"]
    AG --> LLM["llm/client.py"]
    RAG --> VDB[("vector.pkl")]
    LLM --> ANT["Anthropic"] & OLL["Ollama"]
    DATA["data/"] -.->|python rag/ingest.py| VDB
```

## Key Design Decisions

**No FAISS** — The vector index uses pure numpy dot product (cosine similarity on L2-normalised vectors). Avoids a known faiss-cpu segfault on macOS during garbage collection, and is fast enough for the current corpus size (~60 chunks).

**Lazy index loading** — `vector.pkl` is loaded into memory on the first request, not at server startup. Subsequent requests reuse the in-memory store.

**Chipset-source boosting** — Rather than filtering by metadata before scoring, the retriever over-fetches (k×3) results and reorders them, putting chipset-specific chunks first. This ensures relevant chipset docs appear in the LLM context even when a general AUTOSAR chunk scores slightly higher.

**Single LLM abstraction** — `llm/client.py` exposes one function (`generate`). Switching between Anthropic and Ollama requires only an `.env` change, with no agent or tool code changes.
