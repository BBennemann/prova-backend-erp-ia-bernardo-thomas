import logging

from fastapi import FastAPI

from app.api.routes import router as api_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)


def create_app() -> FastAPI:
    application = FastAPI(
        title="FastAPI Aggregator",
        description=(
            "Serviço agregador assíncrono com timeout individual, "
            "retry com backoff exponencial e graceful degradation."
        ),
        version="0.1.0",
    )
    application.include_router(api_router)
    return application


app = create_app()
