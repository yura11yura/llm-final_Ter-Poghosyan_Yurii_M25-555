from celery import shared_task
from aiogram import Bot
from app.core.config import settings
from app.services.openrouter_client import OpenRouterClient

@shared_task(name="llm_request")
def llm_request(tg_chat_id: int, prompt: str, system: str = None, temperature: float = 0.7):
    """
    Celery задача для вызова LLM и отправки ответа пользователю.

    Аргументы:
        tg_chat_id - ID чата Telegram
        prompt - текст запроса
        system - системная инструкция (опционально)
        temperature - температура генерации
    """
    import asyncio
    async def _process():
        client = OpenRouterClient()
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        answer = await client.chat_completion(messages, temperature)

        bot = Bot(token=settings.telegram_bot_token)
        await bot.send_message(chat_id=tg_chat_id, text=answer)
        await bot.session.close()

    asyncio.run(_process())