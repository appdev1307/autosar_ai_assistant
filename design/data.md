# Data & Knowledge Base Design

## Structure

```
data/
├── autosar/                        ← AUTOSAR standard concepts
│   ├── classic_overview.txt        (layers, SWC types, ports, ARXML, methodology)
│   ├── bsw_communication.txt       (COM, PDUR, CANIF, CANNM, CANTP, LIN, Ethernet, SecOC)
│   ├── bsw_diagnostics.txt         (DCM UDS services, DEM DTC lifecycle, FIM, OBD)
│   ├── bsw_memory.txt              (NvM, MemIf, Fee, Fls, Ea, Eep)
│   ├── bsw_os.txt                  (OSEK tasks, ISRs, alarms, schedule tables, multicore)
│   ├── mcal_overview.txt           (ADC, CAN, DIO, PORT, SPI, GPT, PWM, ICU, WDG, MCU)
│   └── rte.txt                     (S/R and C/S APIs, runnables, IRVs, error codes)
└── chipsets/                       ← MCU-family specific MCAL reference
    ├── infineon_aurix_tc3xx.txt    (TriCore, EVADC, MULTICAN+, QSPI, GTM, SMU, iLLD)
    ├── nxp_s32k3xx.txt             (Cortex-M7, SAR ADC, FlexCAN, eMIOS, LPSPI, RTD)
    ├── renesas_rh850_e2x.txt       (G4MH, ADCA, RCANFD, CSIH, RLIN3, TAUD, ECM)
    ├── stm_spc58.txt               (e200z4/z7, SAR ADC, M_CAN, DSPI, FlexRay, FCCU)
    └── ti_tms570.txt               (Cortex-R4F, MibADC, DCAN, MibSPI, N2HET, CCM-R4)
```

## Document → Chunk → Embedding Flow

```mermaid
flowchart LR
    subgraph doc["Source Document"]
        RAW["raw text\n~600 words"]
    end

    subgraph chunks["Chunks (150w, 30w overlap)"]
        C1["chunk 1\nwords 0–150"]
        C2["chunk 2\nwords 120–270"]
        C3["chunk 3\nwords 240–390"]
        C4["..."]
    end

    subgraph store["vector.pkl entry"]
        META["{text: str,\nsource: 'chipsets/infineon_aurix_tc3xx.txt'}"]
        EMB["embedding: float32[384]"]
    end

    RAW --> C1 & C2 & C3 & C4
    C1 --> META
    C1 --> EMB
```

## Chunk Metadata Schema

Each entry in `vector.pkl` is a Python dict:

```python
{
    "text":   str,   # raw chunk text (150 words, overlapping)
    "source": str,   # relative path from data/ e.g. "chipsets/nxp_s32k3xx.txt"
}
```

The `source` field is used by the retriever to boost chipset-specific chunks when a chipset is detected in the query.

## Source → Chipset Key Mapping

| Source file | Chipset filter key |
|-------------|-------------------|
| `chipsets/infineon_aurix_tc3xx.txt` | `aurix` |
| `chipsets/nxp_s32k3xx.txt` | `s32k` |
| `chipsets/renesas_rh850_e2x.txt` | `rh850` |
| `chipsets/stm_spc58.txt` | `spc58` |
| `chipsets/ti_tms570.txt` | `tms570` |
| `autosar/*.txt` | (general — not boosted for any specific chipset) |

## Current Index Stats

| Metric | Value |
|--------|-------|
| Total source files | 12 |
| Total chunks | 59 |
| Embedding dimensions | 384 |
| Index file | `vector.pkl` |
| Index size on disk | ~90 KB |
| Search complexity | O(N × D) — brute-force cosine, fast for N < 10,000 |

## Extending the Knowledge Base

To add new content:

1. Drop `.txt` files into `data/autosar/` (standard content) or `data/chipsets/` (new MCU family).
2. Rebuild the index:
   ```bash
   python rag/ingest.py
   ```
3. For a new chipset to be auto-detected, add its keywords to `CHIPSET_KEYWORDS` in `agents/agent.py` and its spec profile to `tools/chipset_tool.py` and `tools/autosar_tool.py`.

For production scale (thousands of documents), replace the numpy brute-force search with a proper vector database (Chroma, Qdrant, Weaviate) while keeping the same `retrieve()` interface.
