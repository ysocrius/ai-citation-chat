import asyncio
from typing import Optional

class JobQueue:
    def __init__(self, max_concurrent_jobs: int = 5):
        self.semaphore = asyncio.Semaphore(max_concurrent_jobs)

    async def acquire(self):
        await self.semaphore.acquire()

    def release(self):
        self.semaphore.release()

    def locked(self) -> bool:
        return self.semaphore.locked()

# Global instance
queue = JobQueue(max_concurrent_jobs=3) # Limit to 3 for demo purposes
