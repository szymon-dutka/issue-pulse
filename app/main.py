from fastapi import FastAPI

from app.api.repositories import router as repositories_router

app = FastAPI(title="issue-pulse")
app.include_router(repositories_router)
