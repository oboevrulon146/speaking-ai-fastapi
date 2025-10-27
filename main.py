import logging.config
import logging

from fastapi import FastAPI
from starlette.exceptions import HTTPException

from config import settings
from routes.ai import prompt_router, ai_router
from services.db import async_create_db_all, AsyncSessionLocal

from routes.ielts import first_part_router, second_part_router, third_part_router, sample_router

logging.config.dictConfig(settings.LOGGING_CONFIG)
logger = logging.getLogger('root')

app = FastAPI()


@app.exception_handler(Exception)
def catch_exceptions(request, exception):
    logger.error(f"Unexpected error: {exception}")
    raise HTTPException(500, "Internal Server Error")


@app.on_event("startup")
async def create_db():
    await async_create_db_all()
    async with AsyncSessionLocal() as session:
        pass

app.include_router(sample_router)
app.include_router(first_part_router)
app.include_router(second_part_router)
app.include_router(third_part_router)
app.include_router(prompt_router)
app.include_router(ai_router)
