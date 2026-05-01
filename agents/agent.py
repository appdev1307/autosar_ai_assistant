from typing import Optional, Tuple
from rag.retriever import retrieve
from tools.autosar_tool import generate_swc, detect_chipset, CHIPSET_PROFILES
from tools.chipset_tool import format_chipset_summary, SUPPORTED_CHIPSETS
from tools.vehicle_tool import get_vehicle_status
from llm.client import generate

CHIPSET_KEYWORDS = {
    "aurix":  ["aurix", "tc3", "tc2", "tricore", "infineon"],
    "s32k":   ["s32k", "nxp", "flexcan", "cortex-m7"],
    "rh850":  ["rh850", "renesas", "g4mh", "rcanfd"],
    "spc58":  ["spc58", "spc57", "chorus", "stm ", "e200"],
    "tms570": ["tms570", "hercules", "dcan", "mibadc", "ti "],
}

def _detect_chipset(query: str) -> Optional[str]:
    q = query.lower()
    for key, kws in CHIPSET_KEYWORDS.items():
        if any(kw in q for kw in kws):
            return key
    return None

def _select_tool(query: str, chipset: Optional[str]) -> Tuple[str, str]:
    """Return (tool_name, tool_output)."""
    q = query.lower()

    if "chipset" in q or "compare" in q or ("what is" in q and chipset):
        if chipset:
            return "chipset_info", format_chipset_summary(chipset)
        supported = ", ".join(SUPPORTED_CHIPSETS)
        return "chipset_info", f"Supported chipsets: {supported}"

    if any(k in q for k in ("generate", "swc", "component", "code", "implement", "autosar")):
        code = generate_swc(query, chipset)
        return "swc_generator", code

    if any(k in q for k in ("battery", "voltage", "fault", "bms", "diagnostic")):
        status = get_vehicle_status()
        return "vehicle_diagnostics", str(status)

    return "none", "No tool applied."

def run_agent(query: str, chipset: str = None) -> dict:
    # Auto-detect chipset if not provided
    if chipset is None:
        chipset = _detect_chipset(query)

    # Retrieve relevant context, prioritising chipset-specific chunks
    context_chunks = retrieve(query, k=5, chipset_filter=chipset)
    context = "\n\n---\n\n".join(context_chunks)

    # Select tool
    tool_name, tool_output = _select_tool(query, chipset)

    # Build chipset context line for prompt
    chipset_line = ""
    if chipset and chipset in CHIPSET_PROFILES:
        profile = CHIPSET_PROFILES[chipset]
        chipset_line = f"Target chipset: {profile['label']} ({profile['core']})"

    prompt = f"""You are an expert AUTOSAR automotive software engineer.
Answer the user's query with precise, technical detail based on the context below.
{chipset_line}

=== AUTOSAR / Chipset Context (from knowledge base) ===
{context}

=== Tool Output ===
Tool used: {tool_name}
{tool_output}

=== User Query ===
{query}

=== Answer ==="""

    answer = generate(prompt)

    return {
        "query": query,
        "chipset": chipset or "generic",
        "tool": tool_name,
        "tool_output": tool_output,
        "answer": answer,
    }
