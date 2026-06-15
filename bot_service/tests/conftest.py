import pytest
from unittest.mock import AsyncMock, patch
from fakeredis.aioredis import FakeRedis

@pytest.fixture
def fake_redis():
    redis = FakeRedis(decode_responses=True)
    return redis

@pytest.fixture
def mock_redis_client(fake_redis):
    with patch("app.bot.handlers.get_redis", new_callable=AsyncMock) as mock:
        mock.return_value = fake_redis
        yield mock