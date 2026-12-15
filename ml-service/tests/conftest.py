import pytest

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.routes import router


@pytest.fixture
def client():
    app = FastAPI()
    app.include_router(router)

    app.state.model = object()

    with TestClient(app) as test_client:
        yield test_client