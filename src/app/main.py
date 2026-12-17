"""HTTP-шар Helpdesk."""

import logging
from time import perf_counter
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import PlainTextResponse

from app import __version__
from app.config import settings
from app.models import Item, ItemCreate, ItemStatus, ItemUpdate
from app.observability import Metrics, log_event
from app.reports import router as reports_router
from app.storage import storage
from app.summary import router as summary_router

app = FastAPI(title=settings.app_name, version=__version__, lifespan=settings.lifespan)

metrics = Metrics()
app.include_router(summary_router)
app.include_router(reports_router)


@app.middleware("http")
async def observe(request: Request, call_next) -> Response:
    request_id = request.state.request_id = uuid4().hex
    start = perf_counter()
    status = 500
    details = {}
    try:
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        status = response.status_code
        return response
    except Exception as exc:
        details["exception"] = type(exc).__name__
        raise
    finally:
        duration_ms = round((perf_counter() - start) * 1000, 3)
        metrics.record(status, duration_ms)
        level = (
            logging.ERROR if status >= 500 else logging.WARNING if status >= 400 else logging.INFO
        )
        log_event(
            "request",
            level,
            request_id=request_id,
            method=request.method,
            path=request.url.path,
            status=status,
            duration_ms=duration_ms,
            **details,
        )


@app.exception_handler(Exception)
async def internal_error(request: Request, exc: Exception) -> Response:
    return PlainTextResponse(
        "Internal Server Error", status_code=500, headers={"X-Request-ID": request.state.request_id}
    )


@app.get("/metrics")
async def get_metrics() -> dict:
    return metrics.snapshot()


@app.get("/health")
def health() -> dict[str, str]:
    """Проста перевірка живості. Потрібна пайплайну і моніторингу."""
    return {"status": "ok", "version": __version__}


@app.get("/items", response_model=list[Item])
def list_items(
    status: ItemStatus | None = None, sort: str = "created_at", q: str = ""
) -> list[Item]:
    newest_first = sort.startswith("-")
    if sort.lstrip("-") != "created_at":
        raise HTTPException(status_code=422, detail="Сортувати можна лише за created_at")

    items = storage.list_all()
    if status is not None:
        items = [item for item in items if item.status == status]
    if q:
        query = q.casefold()
        items = [item for item in items if query in item.title.casefold()]
    # id як другий ключ: дві заявки, створені в ту саму мікросекунду, однаково
    # розвертаються при sort=-created_at.
    return sorted(items, key=lambda item: (item.created_at, item.id), reverse=newest_first)


@app.post("/items", response_model=Item, status_code=201)
def create_item(payload: ItemCreate, request: Request) -> Item:
    item = storage.add(payload)
    log_event("item.created", request_id=request.state.request_id, item_id=item.id)
    return item


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int) -> Item:
    item = storage.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.patch("/items/{item_id}", response_model=Item)
def update_item(item_id: int, payload: ItemUpdate) -> Item:
    item = storage.update(item_id, payload)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int) -> Response:
    if not storage.delete(item_id):
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return Response(status_code=204)
