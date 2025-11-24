"""FastAPI application entrypoint."""

from fastapi import FastAPI

from .routers import health_router


def create_app() -> FastAPI:
    app = FastAPI(title="Email Verify API", version="0.1.0")
    app.include_router(health_router)
    return app


app = create_app()


