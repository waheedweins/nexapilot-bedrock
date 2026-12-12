"""
Purpose: Centralized LLM Gateway supporting Groq (Free Tier) and AWS Bedrock
"""

import os
from langchain_core.messages import HumanMessage
from app.logging_config import get_logger

logger = get_logger(__name__)

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq").strip().lower()

if LLM_PROVIDER == "groq":
    from langchain_groq import ChatGroq

    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    GROQ_MAIN_MODEL = os.getenv("GROQ_MAIN_MODEL", "openai/gpt-oss-120b")
    GROQ_FAST_MODEL = os.getenv("GROQ_FAST_MODEL", "openai/gpt-oss-20b")

    main_llm = ChatGroq(
        model=GROQ_MAIN_MODEL,
        api_key=GROQ_API_KEY,
        temperature=0.2,
        max_retries=2,
    )
    fast_llm = ChatGroq(
        model=GROQ_FAST_MODEL,
        api_key=GROQ_API_KEY,
        temperature=0.0,
        max_retries=2,
    )
    _main_model_label = GROQ_MAIN_MODEL
    _fast_model_label = GROQ_FAST_MODEL
else:
    from langchain_aws import ChatBedrock

    AWS_REGION = os.getenv("BEDROCK_REGION", "us-east-1")
    BEDROCK_MAIN_MODEL = os.getenv("BEDROCK_MAIN_MODEL", "us.amazon.nova-micro-v1:0")
    BEDROCK_FAST_MODEL = os.getenv("BEDROCK_FAST_MODEL", "us.amazon.nova-micro-v1:0")

    main_llm = ChatBedrock(
        model_id=BEDROCK_MAIN_MODEL,
        region_name=AWS_REGION,
        temperature=0.2,
    )
    fast_llm = ChatBedrock(
        model_id=BEDROCK_FAST_MODEL,
        region_name=AWS_REGION,
        temperature=0.0,
    )
    _main_model_label = BEDROCK_MAIN_MODEL
    _fast_model_label = BEDROCK_FAST_MODEL


def get_main_llm():
    return main_llm


def get_fast_llm():
    return fast_llm


async def call_lite_llm(prompt: str, system_instruction: str = None, use_fast: bool = True) -> str:
    """Sends a prompt through the configured LLM provider."""
    selected_llm = fast_llm if use_fast else main_llm
    model_label = _fast_model_label if use_fast else _main_model_label

    try:
        messages = []
        if system_instruction:
            messages.append(HumanMessage(content=f"System Instruction: {system_instruction}"))
        messages.append(HumanMessage(content=prompt))

        response = await selected_llm.ainvoke(messages)
        return response.content

    except Exception as e:
        logger.error(
            "llm_invocation_failed",
            provider=LLM_PROVIDER,
            model=model_label,
            error=str(e),
        )
        return f"Warm (Fallback default due to {LLM_PROVIDER} LLM error)"
