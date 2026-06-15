from aiogram import Router, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from app.core.jwt import decode_and_validate
from app.infra.redis import get_redis
from app.tasks.llm_tasks import llm_request

router = Router()

@router.message(Command("token"))
async def handle_token(message: types.Message, state: FSMContext):
    """
    Обработчик команды /token. Сохраняет JWT в Redis.
    """
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        await message.answer("Usage: /token <your_jwt>")
        return
    jwt_token = parts[1]

    try:
        payload = decode_and_validate(jwt_token)
        user_id = payload.get("sub")
        if not user_id:
            await message.answer("Invalid token: missing sub")
            return
    except ValueError as e:
        await message.answer(f"Invalid token: {e}")
        return

    redis = await get_redis()
    key = f"token:{message.from_user.id}"
    await redis.set(key, jwt_token)
    await message.answer("Token saved. You can now send me messages.")

@router.message()
async def handle_message(message: types.Message, state: FSMContext):
    """
    Обработчик обычных текстовых сообщений.
    Проверяет наличие валидного JWT, затем отправляет задачу в Celery.
    """
    redis = await get_redis()
    key = f"token:{message.from_user.id}"
    jwt_token = await redis.get(key)
    if not jwt_token:
        await message.answer("You are not authorized. Please get JWT from Auth Service and use /token <jwt>")
        return

    try:
        decode_and_validate(jwt_token)
    except ValueError:
        await redis.delete(key)
        await message.answer("Token expired or invalid. Please re-authorize with /token <jwt>")
        return

    llm_request.delay(message.from_user.id, message.text)
    await message.answer("Your request has been queued. I will reply soon.")