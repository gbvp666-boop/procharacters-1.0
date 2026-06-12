import pytest
from fastapi.testclient import TestClient

from main import app
from services.memory.manager import SessionManager
from services.memory.storage import MemoryStorage


@pytest.fixture
def test_client():
    return TestClient(app)


@pytest.fixture
async def memory_storage():
    storage = MemoryStorage()
    yield storage


@pytest.fixture
async def test_session_manager(memory_storage):
    return SessionManager(storage=memory_storage)
