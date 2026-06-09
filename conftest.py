import os
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from main import app, Base, get_db

TEST_DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5433/ecommerce_test"
)

assert TEST_DATABASE_URL is not None and "5433" in TEST_DATABASE_URL, (
    "DATABASE_URL não configurada ou aponta para o banco errado. "
    "Execute: export DATABASE_URL='postgresql://postgres:postgres@localhost:5433/ecommerce_test'"
)

test_engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

@pytest.fixture
def client():
    Base.metadata.create_all(bind=test_engine)
    
    def override_get_db():
        try:
            db = TestingSessionLocal()
            yield db
        finally:
            db.close()
            
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as c:
        yield c
        
    Base.metadata.drop_all(bind=test_engine)
    app.dependency_overrides.clear()

@pytest.fixture
def produto_existente(client):
    payload = {
        "nome": "Produto de Teste",
        "preco": 99.90,
        "estoque": 10,
        "ativo": True
    }
    response = client.post("/produtos", json=payload)
    assert response.status_code == 201
    return response.json()
