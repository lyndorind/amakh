import logging

from fastapi import FastAPI

from .notes import router as notes_router
from .telemetry import request_counter, setup_telemetry, tracer

logger = logging.getLogger("my_rest_api")

app = FastAPI()
setup_telemetry(app)
app.include_router(notes_router)


@app.get("/")
def read_root():
    with tracer.start_as_current_span("read_root_handler"):
        request_counter.add(1, {"route": "/", "method": "GET"})
        logger.info("Handled request to root endpoint '/'")
        return {"message": "Welcome to the REST API"}


@app.get("/items")
def get_items():
    with tracer.start_as_current_span("fetch_items_list") as span:
        items = [
            {"item_id": 1, "name": "Double Espresso"},
            {"item_id": 2, "name": "Sleepless Night"},
            {"item_id": 3, "name": "Successful Git Push"},
        ]
        span.set_attribute("items.count", len(items))
        request_counter.add(1, {"route": "/items", "method": "GET"})
        logger.info("Returned items list (count: %d)", len(items))
        return items
