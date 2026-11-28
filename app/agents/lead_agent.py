"""Lead Agent — scores and qualifies a lead using research notes.

Uses the centralized Bedrock LLM client (Nova Micro / Claude Sonnet)
when configured, falling back to deterministic heuristics for tests and CI/CD.
"""

from app.agents.base import GraphState, log_step
from app.config import get_settings
from app.core.llm import call_lite_llm

name = "lead_agent"


async def _score_with_llm(payload: dict, research_notes: list[dict]) -> tuple[str, str]:
    settings = get_settings()

    # Use the centralized Bedrock LLM client when provider is set to bedrock and not in test/CI
    if settings.llm_provider.lower() == "bedrock" and not settings.is_test:
        try:
            prompt = f"""
            Analyze the following business lead and research notes. 
            Classify the lead score strictly as 'hot', 'warm', or 'cold'.
            Provide a concise reasoning for your decision.

            Payload: {payload}
            Research Notes: {research_notes}
            """
            system_prompt = "You are an expert AI Lead Qualification Agent."

            # Asynchronously call Bedrock using the fast model for classification tasks
            response_content = await call_lite_llm(prompt, system_instruction=system_prompt, use_fast=True)
            response_text = response_content.strip().lower()
            
            score = "warm"
            if "hot" in response_text[:20]:
                score = "hot"
            elif "cold" in response_text[:20]:
                score = "cold"

            return score, response_content
            
        except Exception:
            # Fall back to heuristic if execution fails
            pass

    # Deterministic fallback heuristic (used in tests / when test environment is active)
    has_website = bool(payload.get("website"))
    has_notes = bool(research_notes) and research_notes[0].get("url") is not None

    if has_website and has_notes:
        return "warm", "Company has an active web presence and research notes were found."
    if has_website:
        return "warm", "Company has a website; research was inconclusive."
    return "cold", "No website or usable research notes were found."


async def run(state: GraphState) -> GraphState:
    payload = state.get("payload", {})
    research_notes = state.get("research_notes", [])

    score, reasoning = await _score_with_llm(payload, research_notes)

    return {
        "lead_score": score,
        "lead_reasoning": reasoning,
        "log": log_step(state, f"{name}: scored lead as '{score}'"),
    }
