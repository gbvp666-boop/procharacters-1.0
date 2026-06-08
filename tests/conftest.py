import pytest
from main import app
from fastapi.testclient import TestClient
from services.memory.storage import MemoryStorage
from services.memory.manager import SessionManager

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
