"""
Test configuration and fixtures.
"""
import pytest
from httpx import AsyncClient
from sqlmodel import SQLModel

from src.main import app


@pytest.fixture
async def client():
    """Async test client fixture."""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac
