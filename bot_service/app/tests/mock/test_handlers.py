import pytest
from unittest.mock import patch, AsyncMock
from aiogram.types import Message, Chat, User
from app.bot.handlers import router
from app.core.jwt import decode_and_validate

@pytest.mark.asyncio
async def test_token_command_saves_token(mock_redis_client, fake_redis):
    message = AsyncMock(spec=Message)
    message.text = "/token valid_jwt"
    message.from_user = User(id=123, is_bot=False, first_name="test")
    message.chat = Chat(id=123, type="private")
    message.answer = AsyncMock()

    with patch("app.bot.handlers.decode_and_validate") as mock_decode:
        mock_decode.return_value = {"sub": "1"}
        await router.message.router.handlers[0].callback(message, None)
        token = await fake_redis.get("token:123")
        assert token == "valid_jwt"
        message.answer.assert_called_with("Token saved. You can now send me messages.")

@pytest.mark.asyncio
async def test_text_message_no_token(mock_redis_client, fake_redis):
    message = AsyncMock(spec=Message)
    message.text = "hello"
    message.from_user = User(id=123, is_bot=False, first_name="test")
    message.answer = AsyncMock()

    await router.message.router.handlers[1].callback(message, None)
    message.answer.assert_called_with("You are not authorized. Please get JWT from Auth Service and use /token <jwt>")

@pytest.mark.asyncio
async def test_text_message_with_valid_token(mock_redis_client, fake_redis):
    await fake_redis.set("token:123", "good_token")
    message = AsyncMock(spec=Message)
    message.text = "hello"
    message.from_user = User(id=123, is_bot=False, first_name="test")
    message.answer = AsyncMock()

    with patch("app.bot.handlers.decode_and_validate") as mock_decode:
        mock_decode.return_value = {"sub": "1"}
        with patch("app.bot.handlers.llm_request.delay") as mock_delay:
            await router.message.router.handlers[1].callback(message, None)
            mock_delay.assert_called_once_with(123, "hello")
            message.answer.assert_called_with("Your request has been queued. I will reply soon.")