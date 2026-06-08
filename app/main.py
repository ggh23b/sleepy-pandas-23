from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import init_db
from app.routes import router as tasks_router


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(title="TODO API", lifespan=lifespan)
app.include_router(tasks_router, prefix="/v1")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
