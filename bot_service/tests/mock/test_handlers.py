import pytest
from unittest.mock import patch, AsyncMock
from aiogram.types import Message, Chat, User
from aiogram.dispatcher.router import Router
from app.bot.handlers import router
from app.bot.handlers import handle_token, handle_message

@pytest.mark.asyncio
async def test_token_command_saves_token(mock_redis_client, fake_redis):
    """Тест команды /token - сохранение токена"""
    message = AsyncMock(spec=Message)
    message.text = "/token valid_jwt"
    message.from_user = User(id=123, is_bot=False, first_name="test")
    message.chat = Chat(id=123, type="private")
    message.answer = AsyncMock()

    with patch("app.bot.handlers.decode_and_validate") as mock_decode:
        mock_decode.return_value = {"sub": "1"}
        await handle_token(message, None)
        token = await fake_redis.get("token:123")
        assert token == "valid_jwt"
        message.answer.assert_called_with("Token saved. You can now send me messages.")

@pytest.mark.asyncio
async def test_text_message_no_token(mock_redis_client, fake_redis):
    """Тест сообщения без токена - отказ в доступе"""
    message = AsyncMock(spec=Message)
    message.text = "hello"
    message.from_user = User(id=123, is_bot=False, first_name="test")
    message.answer = AsyncMock()
    await fake_redis.delete("token:123")
    await handle_message(message, None)
    
    message.answer.assert_called_with(
        "You are not authorized. Please get JWT from Auth Service and use /token <jwt>"
    )

@pytest.mark.asyncio
async def test_text_message_with_valid_token(mock_redis_client, fake_redis):
    """Тест сообщения с валидным токеном - отправка задачи в Celery"""
    await fake_redis.set("token:123", "good_token")
    
    message = AsyncMock(spec=Message)
    message.text = "hello"
    message.from_user = User(id=123, is_bot=False, first_name="test")
    message.answer = AsyncMock()

    with patch("app.bot.handlers.decode_and_validate") as mock_decode:
        mock_decode.return_value = {"sub": "1"}
        with patch("app.bot.handlers.llm_request.delay") as mock_delay:
            await handle_message(message, None)
            mock_delay.assert_called_once_with(123, "hello")
            message.answer.assert_called_with("Your request has been queued. I will reply soon.")

@pytest.mark.asyncio
async def test_text_message_with_expired_token(mock_redis_client, fake_redis):
    """Тест сообщения с просроченным токеном - удаление токена и отказ"""
    await fake_redis.set("token:123", "expired_token")
    
    message = AsyncMock(spec=Message)
    message.text = "hello"
    message.from_user = User(id=123, is_bot=False, first_name="test")
    message.answer = AsyncMock()

    with patch("app.bot.handlers.decode_and_validate") as mock_decode:
        mock_decode.side_effect = ValueError("Token expired")
        with patch("app.bot.handlers.llm_request.delay") as mock_delay:
            await handle_message(message, None)
            token = await fake_redis.get("token:123")
            assert token is None
            mock_delay.assert_not_called()
            message.answer.assert_called_with("Token expired or invalid. Please re-authorize with /token <jwt>")