# RAG Pipeline Design

## Overview

The RAG (Retrieval-Augmented Generation) pipeline has two distinct phases: **offline ingestion** (run once to build the index) and **online retrieval** (run on every query).

## Offline: Ingest Pipeline

```mermaid
flowchart TD
    subgraph Input
        D1["data/autosar/*.txt<br/>(7 files)"]
        D2["data/chipsets/*.txt<br/>(5 files)"]
    end

    subgraph ingest.py
        LD["load_docs()<br/>os.walk → (text, source_path)"]
        CK["chunk()<br/>150-word windows<br/>30-word overlap"]
        MD["build doc metadata<br/>{text, source}"]
        EB["get_embeddings_batch()<br/>sentence-transformers<br/>all-MiniLM-L6-v2<br/>→ (N, 384) float32"]
        NI["numpy array<br/>L2-normalised vectors"]
        SV["pickle.dump()<br/>→ vector.pkl<br/>{docs: [...], embeddings: ndarray}"]
    end

    D1 & D2 --> LD
    LD --> CK --> MD --> EB --> NI --> SV
```

### Chunking Strategy

```
Original document (e.g. 600 words):
│◄────── chunk 1 (150w) ──────►│
                    │◄── chunk 2 (150w) ──────►│
                                    │◄── chunk 3 (150w) ──────►│

step = 150 - 30 = 120 words per slide
overlap = 30 words → preserves context at chunk boundaries
```

## Online: Query Pipeline

```mermaid
flowchart TD
    subgraph retriever.py
        QE["get_embedding(query)<br/>→ (384,) float32, normalised"]
        CS["numpy dot product<br/>scores = embeddings @ q_emb<br/>shape: (N,)"]
        RK["argsort descending<br/>ranked indices"]
        CF{"chipset_filter<br/>set?"}
        CP["prioritise chunks<br/>where source contains<br/>chipset key"]
        GP["fill remaining slots<br/>from general results"]
        TOP["return top-k<br/>(default k=5)"]
    end

    VDB[("vector.pkl")] --> CS
    QE --> CS
    CS --> RK --> CF
    CF -->|yes| CP --> GP --> TOP
    CF -->|no| TOP
```

### Why Cosine Similarity

Embeddings are L2-normalised at both ingest and query time. Cosine similarity between two normalised vectors equals their dot product:

```
cosine_sim(a, b) = a · b     (when |a| = |b| = 1)
```

This means a single `matrix @ vector` call over the full embedding store gives cosine similarity for all chunks in one operation — no loop needed.

### Chipset Boosting

When the agent detects a chipset, the retriever over-fetches `k×3` results and splits them into two buckets before selecting the final top-k:

```
chipset_results  ← chunks whose source path contains the chipset key
general_results  ← everything else

final = (chipset_results + general_results)[:k]
```

This ensures chipset-specific documentation appears first in the LLM context even if a general AUTOSAR chunk scored slightly higher by cosine distance.

## Embedding Model

| Property | Value |
|----------|-------|
| Model | `all-MiniLM-L6-v2` |
| Dimensions | 384 |
| Max input tokens | 256 |
| Size on disk | ~90 MB (cached in `~/.cache/huggingface/`) |
| Normalisation | L2, applied at encode time |
| Suited for | Semantic similarity on short technical passages |
