import os, json, asyncio, asyncpg

async def main():
    url = os.environ["DATABASE_URL"].replace("postgresql+asyncpg://", "postgresql://")
    conn = await asyncpg.connect(url)
    rows = await conn.fetch(
        "SELECT id, status, created_at, state FROM agent_sessions ORDER BY created_at DESC LIMIT 2"
    )
    for r in rows:
        print("=== ID:", r["id"], "| STATUS:", r["status"], "| CREATED:", r["created_at"])
        print(json.dumps(json.loads(r["state"]), indent=2))
    await conn.close()

asyncio.run(main())
