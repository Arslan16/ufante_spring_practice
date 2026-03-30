import logging
import sys
import uvicorn

from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse, JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.middleware import SlowAPIMiddleware
from slowapi.errors import RateLimitExceeded

from handlers import client_rt, unauth_client_rt
from config import HOST, PORT, PROJECT_NAME, STATIC_FILES, limiter
from logger import logger


app: FastAPI = FastAPI(
    root_path=f"/{PROJECT_NAME}",
    docs_url=None,
    redoc_url=None,
    openapi_url=None
)
"Главное приложений FastAPI"

app.state.limiter = limiter
app.add_middleware(SlowAPIMiddleware)
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.mount("/static", STATIC_FILES, "static")
app.include_router(client_rt)
app.include_router(unauth_client_rt)


@app.exception_handler(400)
async def bad_response_handler(request: Request, exc: Exception):
    return RedirectResponse("/login", 307)

@app.exception_handler(401)
async def unauthorized_response_handler(request: Request, exc: Exception):
    return RedirectResponse("/login", 307)


@app.exception_handler(Exception)
async def exception_handler(request: Request, exc: Exception):
    logger.exception(exc, logger.get_request_info(request))
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal Server Error"}
    )


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    uvicorn.run(app, host=HOST, port=int(PORT))
