import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from database import init_db
from routers import records


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(title="Personal Finance API", lifespan=lifespan)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.perf_counter()
    response = await call_next(request)
    duration_ms = (time.perf_counter() - start_time) * 1000
    print(f"{request.method} {request.url.path} - {response.status_code} ({duration_ms:.2f}ms)")
    return response


app.include_router(records.router)