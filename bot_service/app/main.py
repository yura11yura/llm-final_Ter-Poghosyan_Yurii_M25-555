from contextlib import asynccontextmanager
import asyncio

from fastapi import FastAPI

from app.core.config import settings
from app.bot.dispatcher import bot, dp
from app.infra.redis import get_redis

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Запуск бота и Redis при старте, корректное завершение."""
    redis = await get_redis()
    await redis.ping()

    task = asyncio.create_task(dp.start_polling(bot))
    yield
    task.cancel()
    await bot.session.close()
    await redis.close()

def create_app() -> FastAPI:
    """
    Создает и конфигурирует приложение FastAPI для Bot Service.
    """
    app = FastAPI(
        title=settings.app_name,
        lifespan=lifespan
    )

    @app.get("/health")
    async def health_check():
        return {"status": "ok", "environment": settings.env}

    return app

app = create_app()