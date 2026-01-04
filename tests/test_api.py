import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

@pytest.fixture(scope="module")
def db_fixture():
    # Return or set up something if needed, else can be empty
    pass

def test_start_execution_with_fixture():
    # Assuming that the id=1 corresponds to your sample data inserted in the fixture
    response = client.post("/start/1")
    assert response.status_code == 200
    data = response.json()
    assert data.get("status") in ("SUCCESS", "FAILED")
