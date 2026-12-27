from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from app.api.router import router
from app.core.logging import configure_logging
from app.core.config import CLIENT_ORIGINS
from app.schemas.common import ErrorResponse

app = FastAPI(title="ReCycleAI API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=CLIENT_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)
app.include_router(router, prefix="/api/v1")
logger = configure_logging()


@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
        '<rect width="64" height="64" rx="14" fill="#0f6b4b"/>'
        '<path d="M32 14c9 0 16 7 16 16 0 10-7 17-16 17-9 0-16-7-16-17 0-9 7-16 16-16z" '
        'fill="#fff"/><path d="M32 21c-5 4-8 9-8 15 5-1 9-4 12-8 2-3 3-6 3-9-3 0-5 1-7 2z" '
        'fill="#0f6b4b"/></svg>'
    )
    return Response(content=svg, media_type="image/svg+xml")


def error(status, message):
    response = ErrorResponse(error={"code": status, "message": message})
    return JSONResponse(response.model_dump(), status_code=status)


@app.exception_handler(HTTPException)
async def http_error(_, exc):
    return error(exc.status_code, exc.detail)


@app.exception_handler(RequestValidationError)
async def invalid(_, exc):
    return error(422, "Invalid request.")


@app.exception_handler(Exception)
async def unexpected(_, exc):
    logger.exception("Unhandled application error", exc_info=exc)
    return error(500, "An unexpected server error occurred.")
