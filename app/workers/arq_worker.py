"""app/workers/arq_worker.py — ARQ Redis Background Worker Definition"""

import uuid

from arq.connections import RedisSettings

from app.config import get_settings
from app.database.session import AsyncSessionLocal
from app.graph.orchestrator import run_orchestrator
from app.logging_config import get_logger
from app.memory import session_store

logger = get_logger(__name__)
settings = get_settings()


async def execute_agent_workflow_task(
    ctx: dict, session_id: str, task_type: str, payload: dict
) -> dict:
    """ARQ worker task that executes the multi-agent workflow

    asynchronously in a separate process/worker.
    """
    logger.info("arq_task_started", session_id=session_id, task_type=task_type)
    session_uuid = uuid.UUID(session_id)

    try:
        initial_state = {
            "session_id": session_id,
            "task_type": task_type,
            "payload": payload,
            "log": [],
        }

        # Execute the LangGraph orchestrator
        final_state = await run_orchestrator(initial_state)

        # Persist final state and status to PostgreSQL
        async with AsyncSessionLocal() as db:
            session = await session_store.get_session(db, session_uuid)
            if session:
                await session_store.update_session_state(
                    db, session, state=dict(final_state), status="completed"
                )

        logger.info("arq_task_completed", session_id=session_id)
        return {"status": "success", "session_id": session_id}

    except Exception as e:
        logger.exception("arq_task_failed", session_id=session_id, error=str(e))
        async with AsyncSessionLocal() as db:
            session = await session_store.get_session(db, session_uuid)
            if session:
                await session_store.update_session_state(
                    db, session, state={"error": str(e)}, status="failed"
                )
        raise e


class WorkerSettings:
    """ARQ Worker configuration settings."""

    redis_settings = RedisSettings.from_dsn(settings.redis_url)
    functions = [execute_agent_workflow_task]
    max_jobs = 10
    job_timeout = 300  # 5 minutes max per agent run
