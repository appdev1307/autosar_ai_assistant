# Agent Design

## Responsibility

The agent (`agents/agent.py`) is the central orchestrator. It receives a query, detects which chipset is relevant, retrieves AUTOSAR knowledge, selects and executes a tool, builds the LLM prompt, and returns a structured response.

## Sequence Diagram

```mermaid
sequenceDiagram
    participant C as Client
    participant A as app.py
    participant AG as agent.py
    participant R as retriever.py
    participant T as tools/
    participant L as llm/client.py

    C->>A: POST /ask {query, chipset?}
    A->>AG: run_agent(query, chipset)

    AG->>AG: _detect_chipset(query)<br/>keyword scan → aurix/s32k/rh850/spc58/tms570/None

    AG->>R: retrieve(query, k=5, chipset_filter)
    R-->>AG: [chunk1, chunk2, ..., chunk5]

    AG->>AG: _select_tool(query, chipset)

    alt keywords: generate/swc/code/implement/autosar
        AG->>T: generate_swc(query, chipset)
        T-->>AG: chipset-specific C code
    else keywords: chipset/compare/what is
        AG->>T: format_chipset_summary(chipset)
        T-->>AG: hardware specs text
    else keywords: battery/voltage/fault/bms/diagnostic
        AG->>T: get_vehicle_status()
        T-->>AG: {battery_health, temperature, fault_code}
    else no match
        AG->>AG: tool = "none"
    end

    AG->>AG: build_prompt(context, tool_output, query)
    AG->>L: generate(prompt)
    L-->>AG: answer text

    AG-->>A: {query, chipset, tool, tool_output, answer}
    A-->>C: HTTP 200 JSON
```

## Chipset Detection Logic

```mermaid
flowchart LR
    Q([query text]) --> lower[".lower()"]
    lower --> K{keyword scan}

    K -->|aurix / tc3 / tc2 / tricore / infineon| AURIX["aurix"]
    K -->|s32k / nxp / flexcan / cortex-m7| S32K["s32k"]
    K -->|rh850 / renesas / g4mh / rcanfd| RH850["rh850"]
    K -->|spc58 / spc57 / chorus / stm / e200| SPC58["spc58"]
    K -->|tms570 / hercules / dcan / mibadc / ti| TMS570["tms570"]
    K -->|no match| GEN["None → generic"]
```

## Tool Routing Decision Tree

```mermaid
flowchart TD
    Q([query]) --> A{contains<br/>chipset/compare<br/>what is + chipset?}
    A -->|yes| CT[chipset_info tool<br/>hardware specs]
    A -->|no| B{contains<br/>generate/swc/code<br/>implement/autosar?}
    B -->|yes| SWC[swc_generator tool<br/>chipset-specific C code]
    B -->|no| C{contains<br/>battery/voltage/fault<br/>bms/diagnostic?}
    C -->|yes| VD[vehicle_diagnostics tool<br/>battery + fault data]
    C -->|no| NONE[no tool<br/>RAG context only]
```

## Prompt Structure

```
You are an expert AUTOSAR automotive software engineer.
Answer the user's query with precise, technical detail based on the context below.
Target chipset: <label> (<core>)         ← injected if chipset detected

=== AUTOSAR / Chipset Context (from knowledge base) ===
<chunk1>
---
<chunk2>  ...up to 5 chunks, chipset-specific chunks prioritised

=== Tool Output ===
Tool used: <tool_name>
<tool_output>

=== User Query ===
<query>

=== Answer ===
```
