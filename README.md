# AUTOSAR AI Assistant

FastAPI AI assistant for AUTOSAR automotive software development. Uses semantic RAG over a structured AUTOSAR knowledge base with agentic tool use for chipset-specific SWC code generation across 5 MCU families.

## Supported Chipsets

| Key | Chipset | Core | CAN | Safety |
|-----|---------|------|-----|--------|
| `aurix` | Infineon AURIX TC3xx | TriCore TC1.8 (4-core, 300 MHz) | MULTICAN+ CAN FD, up to 18 nodes | ASIL-D, SMU |
| `s32k` | NXP S32K3xx | Arm Cortex-M7 (240 MHz) | FlexCAN CAN FD, up to 6 nodes | ASIL-D, FCCU, HSE |
| `rh850` | Renesas RH850/E2x | G4MH (6-core, 240 MHz) | RCANFD CAN FD, up to 14 ch | ASIL-D, ECM |
| `spc58` | STM SPC58 Chorus | Power Architecture e200z4/z7 (200 MHz) | M_CAN CAN FD, up to 8 nodes | ASIL-D, FCCU |
| `tms570` | TI TMS570 Hercules | Cortex-R4F lockstep (220 MHz) | DCAN 2.0B, 3 nodes | ASIL-D, CCM-R4 |

## Project Structure

```
autosar_ai_assistant/
├── app.py              # FastAPI server
├── config.py           # LLM provider, embedding model, chipset config
├── setup_ollama.sh     # Interactive Ollama model downloader
├── agents/agent.py     # Chipset detection, tool routing, RAG + LLM pipeline
├── llm/client.py       # Anthropic / Ollama abstraction
├── rag/
│   ├── embeddings.py   # sentence-transformers all-MiniLM-L6-v2 (384-dim)
│   ├── ingest.py       # Recursive data/ scan, overlapping chunks, numpy index
│   └── retriever.py    # Cosine similarity search with chipset-source boosting
├── tools/
│   ├── autosar_tool.py # Chipset-aware AUTOSAR SWC code generator
│   ├── chipset_tool.py # Chipset specs lookup (5 MCU families)
│   └── vehicle_tool.py # Vehicle diagnostics (battery, temp, fault codes)
└── data/
    ├── autosar/        # AUTOSAR BSW, OS, RTE, MCAL knowledge base
    └── chipsets/       # Per-chipset MCAL reference (one file per MCU family)
```

## Setup

### 1. Install dependencies

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

The `sentence-transformers` model (~90 MB) is downloaded automatically on first run.

### 2. Configure LLM provider

**Anthropic Claude (cloud):**
```bash
cat > .env << 'EOF'
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-your-key-here
EOF
```

**Ollama + Qwen (local, free):**
```bash
brew install ollama
bash setup_ollama.sh       # interactive: choose 1.5b / 7b / 14b
cat > .env << 'EOF'
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2:1.5b
EOF
```

### 3. Build the knowledge index

```bash
python rag/ingest.py
# Embedding 59 chunks ... Built index: 59 chunks, dim=384. Saved to vector.pkl
```

### 4. Start the server

```bash
ollama serve                  # Ollama only — run in a separate terminal
uvicorn app:app --reload
```

## API

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Health check + supported chipsets list |
| POST | `/ask` | Query the assistant |

**POST /ask**
```json
{ "query": "How do I configure CAN FD on AURIX TC3xx?", "chipset": "aurix" }
```

`chipset` is optional — the agent auto-detects it from keywords in the query.

**Response**
```json
{
  "query": "...",
  "chipset": "aurix",
  "tool": "swc_generator",
  "tool_output": "/* AUTOSAR SWC: CanHandler ... */",
  "answer": "On AURIX TC3xx, CAN FD is provided by MULTICAN+ ..."
}
```

**Tool routing**

| Query keywords | Tool |
|----------------|------|
| `generate`, `swc`, `code`, `implement`, `autosar` | `swc_generator` — chipset-specific C code |
| `chipset`, `compare`, or `what is` + chipset name | `chipset_info` — hardware specs |
| `battery`, `voltage`, `fault`, `bms`, `diagnostic` | `vehicle_diagnostics` |
| anything else | RAG context only |

## Test Cases

### SWC Code Generation

**TC1 — Battery monitor, AURIX (auto-detected)**
```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"query":"Generate battery monitor SWC for AURIX TC3xx"}'
```
Expected: `chipset=aurix`, `tool=swc_generator`, C code with `IfxEvadc_Adc.h` and MULTICAN+ includes.

**TC2 — Motor controller, NXP S32K (explicit chipset)**
```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"query":"Generate motor controller SWC with PWM output", "chipset":"s32k"}'
```
Expected: `chipset=s32k`, C code with `S32K344.h` and eMIOS PWM includes.

**TC3 — CAN handler, Renesas RH850 (auto-detected)**
```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"query":"Generate CAN handler SWC for RH850"}'
```
Expected: `chipset=rh850`, C code with `rh850_reg.h` and RCANFD includes.

**TC4 — Diagnostic manager, TI TMS570 (explicit chipset)**
```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"query":"Generate diagnostic manager SWC", "chipset":"tms570"}'
```
Expected: `chipset=tms570`, C code with `esm.h` and MibADC includes.

**TC5 — Generic SWC (no chipset)**
```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"query":"Generate a temperature sensor SWC"}'
```
Expected: `chipset=generic`, generic AUTOSAR SWC stub with no chipset-specific headers.

---

### Chipset Info

**TC6 — Get AURIX specs**
```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"query":"What chipset is AURIX TC3xx?"}'
```
Expected: `tool=chipset_info`, hardware specs table (CAN nodes, ADC channels, flash, MCAL, toolchain).

**TC7 — Compare chipsets**
```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"query":"Compare NXP S32K3xx and Renesas RH850 for a BMS application"}'
```
Expected: `tool=chipset_info`, specs for one or both chipsets with LLM comparison in `answer`.

---

### Vehicle Diagnostics

**TC8 — Battery fault query**
```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"query":"What is the current battery voltage and fault code?"}'
```
Expected: `tool=vehicle_diagnostics`, response includes `battery_health`, `temperature`, `fault_code`.

---

### AUTOSAR Concepts (RAG only)

**TC9 — UDS diagnostics**
```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"query":"Explain the DCM UDS 0x27 SecurityAccess service"}'
```
Expected: `tool=none`, answer explains seed-key authentication from the DCM knowledge base.

**TC10 — NvM configuration**
```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"query":"How does AUTOSAR NvM ReadAll work at ECU startup?"}'
```
Expected: `tool=none`, answer explains NvM block restore flow from the memory knowledge base.

**TC11 — AUTOSAR OS tasks**
```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"query":"What is the difference between basic and extended tasks in AUTOSAR OS?"}'
```
Expected: `tool=none`, answer explains OSEK task types from the OS knowledge base.

**TC12 — RTE communication**
```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"query":"How does sender-receiver communication work in AUTOSAR RTE?"}'
```
Expected: `tool=none`, answer explains Rte_Read/Rte_Write APIs and data consistency.

## Troubleshooting

**`invalid_api_key`** — check `ANTHROPIC_API_KEY` in `.env` and restart the server.

**Ollama `connection refused`** — start Ollama first: `ollama serve`.

**Ollama `model not found`** — run `ollama pull qwen2:1.5b`, verify with `ollama list`.

**`vector.pkl not found`** — run `python rag/ingest.py` before starting the server.

**Port 8000 in use** — use `uvicorn app:app --port 8001 --reload`.

## Extending the Knowledge Base

Drop `.txt` files into `data/autosar/` or `data/chipsets/`, then rebuild:
```bash
python rag/ingest.py
```

## Knowledge Base — Current Limitation

> **Note:** The files in `data/` are currently written from general training knowledge of published AUTOSAR and chipset documentation. They are not directly extracted from official specification PDFs or vendor manuals. Concepts, module names, and APIs are accurate, but specific details (exact register names, channel counts per silicon variant, version-specific behaviour) should be verified against official sources before use in production.

## Future Work

### 1. Replace `data/` with content from official published sources

The current knowledge base should be replaced with text extracted directly from the following public documents:

| Source | Document | What to extract |
|--------|----------|-----------------|
| [autosar.org](https://www.autosar.org/standards/classic-platform) | SWS PDFs (one per BSW module) | Module APIs, configuration parameters, state machines |
| [Infineon AURIX Expert Training](https://www.infineon.com/aurix-expert-training) | iLLD API docs, TC3xx User Manual | Peripheral registers, MCAL config, code examples |
| [NXP S32K](https://www.nxp.com/s32k) | RTD User Guide, S32K3xx Reference Manual | FlexCAN, SAR ADC, eMIOS MCAL APIs |
| [Renesas RH850](https://www.renesas.com/rh850) | RH850/U2A Hardware Manual | ADCA, RCANFD, CSIH register maps |
| [ST SPC58](https://www.st.com/spc5) | SPC58 Reference Manual, SPC5Studio docs | M_CAN, DSPI, SAR ADC MCAL |
| [TI TMS570](https://www.ti.com/product/TMS570LC4357) | Technical Reference Manual (TRM) | MibADC, DCAN, N2HET, HALCoGen APIs |

Suggested ingestion approach:
```bash
pip install pymupdf          # or pdfplumber
# extract text from PDFs → save as .txt → python rag/ingest.py
```

### 2. Upgrade embedding model

Replace `all-MiniLM-L6-v2` with a domain-tuned model for better retrieval on automotive/embedded technical text:
- `BAAI/bge-base-en-v1.5` — stronger general technical retrieval
- A fine-tuned model on AUTOSAR spec language (future research)

### 3. Scale vector store

For large document sets (full AUTOSAR spec suite = hundreds of PDFs), replace the numpy brute-force search with a proper vector database while keeping the same `retrieve()` interface:
- [Chroma](https://www.trychroma.com) — lightweight, embedded
- [Qdrant](https://qdrant.tech) — production-grade, supports metadata filtering
- [Weaviate](https://weaviate.io) — good for hybrid keyword + vector search

### 4. Add more chipsets

Extend `tools/autosar_tool.py`, `tools/chipset_tool.py`, and `agents/agent.py` with additional MCU families:
- Infineon AURIX TC2xx (previous generation)
- NXP S32G (vehicle networking, AUTOSAR Adaptive)
- Renesas RH850/U2B
- STM SPC57 series

### 5. AUTOSAR Adaptive Platform support

The current knowledge base covers Classic Platform only. Add `data/adaptive/` with content covering:
- ARA (AUTOSAR Runtime for Adaptive Applications)
- Service-oriented communication (SOME/IP, DDS)
- Execution Management, Communication Management
- Adaptive AUTOSAR on Linux-based SoCs (TI TDA4VM, NXP S32G)

## References

- AUTOSAR: https://www.autosar.org/standards
- Infineon AURIX: https://www.infineon.com/aurix
- NXP S32K: https://www.nxp.com/s32k
- Renesas RH850: https://www.renesas.com/rh850
- ST SPC58: https://www.st.com/spc5
- TI TMS570: https://www.ti.com/hercules
- Anthropic API: https://docs.anthropic.com
- Ollama: https://github.com/ollama/ollama
