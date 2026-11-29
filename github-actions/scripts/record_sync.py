"""Record that the daily sync finished successfully.

Runs as the last step of the Daily MF Sync workflow. GitHub only reaches a step
after every earlier step passed, so a failed run never moves this timestamp.
The Fund Explorer reads it to show "Data updated ...".
"""
import asyncio, os, datetime
import aiohttp
import d1


async def main():
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    run = os.environ.get("GITHUB_RUN_ID", "")
    async with aiohttp.ClientSession() as s:
        await d1.q(s, "CREATE TABLE IF NOT EXISTS sync_status (key TEXT PRIMARY KEY, value TEXT, updated_at TEXT)")
        for k, v in (("last_sync", now), ("last_sync_run", run)):
            await d1.q(s, "INSERT INTO sync_status (key, value, updated_at) VALUES (?, ?, datetime('now')) "
                          "ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at", [k, v])
    print("Recorded successful sync at", now, "run", run)


if __name__ == "__main__":
    asyncio.run(main())
