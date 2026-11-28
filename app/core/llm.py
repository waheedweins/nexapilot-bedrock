"""
Purpose: Centralized Bedrock LLM Gateway with Dual-Model Routing Support
--------------------------------------------------------------------------------
Provides fast models (Amazon Nova Micro) for classification and routing,
and capable models (Claude Sonnet) for deep reasoning and research.
"""

import os
from langchain_aws import ChatBedrock
from langchain_core.messages import HumanMessage
from app.logging_config import get_logger

logger = get_logger(__name__)

AWS_REGION = os.getenv("BEDROCK_REGION", "us-east-1")
MAIN_MODEL_ID = os.getenv("BEDROCK_MAIN_MODEL", "anthropic.claude-3-5-sonnet-20241022-v2:0")
FAST_MODEL_ID = os.getenv("BEDROCK_FAST_MODEL", "amazon.nova-micro-v1:0")

# 1. Main Capable Model for Complex Reasoning & Agent Planning (Claude Sonnet)
main_llm = ChatBedrock(
    model_id=MAIN_MODEL_ID,
    region_name=AWS_REGION,
    temperature=0.2,
)

# 2. Fast & Economical Model for Classification & Lead Scoring (Amazon Nova Micro)
fast_llm = ChatBedrock(
    model_id=FAST_MODEL_ID,
    region_name=AWS_REGION,
    temperature=0.0,
)


def get_main_llm():
    return main_llm


def get_fast_llm():
    return fast_llm


async def call_lite_llm(prompt: str, system_instruction: str = None, use_fast: bool = True) -> str:
    """Sends a prompt through Bedrock (using Nova Micro for fast tasks or Sonnet for complex tasks)."""
    selected_llm = fast_llm if use_fast else main_llm

    try:
        messages = []
        if system_instruction:
            messages.append(HumanMessage(content=f"System Instruction: {system_instruction}"))
        messages.append(HumanMessage(content=prompt))

        response = await selected_llm.ainvoke(messages)
        return response.content
        
    except Exception as e:
        logger.error("bedrock_llm_invocation_failed", error=str(e), model=selected_llm.model_id)
        return "Warm (Fallback default due to Bedrock LLM error)"
