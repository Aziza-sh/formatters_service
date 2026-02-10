import logging
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from typing_extensions import Annotated
from pydantic import BaseModel, StringConstraints
from dispatcher import run_format_with_timeout
from prometheus_fastapi_instrumentator import Instrumentator, metrics

FORMAT_TIMEOUT = 10  # секунд на форматирование
MAX_LINES = 5000  # ограничение строк
RATE_LIMIT = "5/minute"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("formatter_service")

limiter = Limiter(key_func=get_remote_address)
app = FastAPI(title="Secure Multi-Language Formatter API")
app.state.limiter = limiter
app.add_middleware(SlowAPIMiddleware)

instrumentator = Instrumentator()


async def extract_language_label(request: Request, response):
    if request.url.path == "/format" and request.method == "POST":
        try:
            body = await request.json()
            lang = body.get("language", "unknown").lower()
        except Exception:
            lang = "unknown"
        return {"language": lang}
    return {"language": "none"}


instrumentator.add(metrics.request_size())
instrumentator.instrument(app)
instrumentator.expose(app)


class FormatRequest(BaseModel):
    language: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=20)
    ]
    code: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50000)
    ]


@app.get("/")
async def root():
    return {"message": "Secure Formatter API is running. Try /docs for Swagger UI."}


@app.post("/format")
@limiter.limit(RATE_LIMIT)
async def format_endpoint(request: Request, payload: FormatRequest):
    lang = payload.language.lower()
    code = payload.code

    lines_count = code.count("\n") + 1
    if lines_count > MAX_LINES:
        logger.warning(f"Rejected request: too many lines ({lines_count}) in {lang}")
        raise HTTPException(status_code=400, detail=f"Too many lines (max {MAX_LINES})")

    formatted, error, tool = await run_format_with_timeout(
        lang, code, timeout=FORMAT_TIMEOUT
    )

    if formatted is None:
        logger.error(f"Formatting failed for {lang} using {tool}: {error}")
        raise HTTPException(status_code=400, detail=error or "Formatting failed")

    return {"language": lang, "tool": tool, "formatted": formatted}



@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    return JSONResponse(
        status_code=429,
        content={"detail": "Rate limit exceeded. Please try again later."},
    )
