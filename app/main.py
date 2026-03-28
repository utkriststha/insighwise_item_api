"""
Application entry point.
Creates the FastAPI app, sets up DB tables, and includes routers.

Environment and Configuration:
# TODO: Add environment variables for the API.
# TODO: Add package management for the API. (poetry, uv)
# TODO: Dockerize the API. - Docker compose file and Dockerfile.
# TODO: Improve Swagger UI and Redoc documentation - use information from package management.

Middleware:
# TODO: Add CORS middleware if frontend clients need to call this API.
# TODO: Add request ID, session ID, correlation Id and timestamp middleware for tracing requests across logs.
# TODO: Add logging for all API requests and responses.
# TODO: Extend exception and error handlers to handle all exceptions and return clean responses.

"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, RedirectResponse
from pydantic import ValidationError

from app.core.database import engine, Base
from app.core.logging_config import setup_logging
from app.api.items import router as items_router

setup_logging()

# Create all tables on startup (dev only)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="InsightWise Item API",
    description="Scalable REST API for managing Items",
    version="1.0.0",
)

# --- Global exception handlers ---

@app.exception_handler(ValidationError)
async def validation_exception_handler(request: Request, exc: ValidationError):
    """Catch Pydantic validation errors and return clean 422 responses."""
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors()},
    )

# --- Routers ---
app.include_router(items_router)

@app.get("/", tags=["Health"])
def health():
    """Simple home endpoint to docs"""
    return RedirectResponse(
        url="/docs",
        status_code=303
    )


@app.get("/health", tags=["Health"])
def health():
    """Simple health check endpoint."""
    return {"status": "ok"}
