"""app/tools/duckduckgo_search.py — Free open-web search using DuckDuckGo"""

from duckduckgo_search import DDGS
from app.logging_config import get_logger

logger = get_logger(__name__)


async def search_via_duckduckgo(query: str, max_results: int = 5) -> list[dict]:
    """Performs a free, keyless open-web search using DuckDuckGo."""
    try:
        with DDGS() as ddgs:
            results = [
                {
                    "title": r.get("title"),
                    "url": r.get("href"),
                    "content": r.get("body"),
                }
                for r in ddgs.text(query, max_results=max_results)
            ]
        return results
    except Exception as e:
        logger.exception("duckduckgo_search_failed", error=str(e))
        return []
