import pytest

def test_listar_produtos_com_banco_vazio(client):
    response = client.get("/produtos")
    assert response.status_code == 200
    assert response.json() == []

def test_criar_produto_persiste_no_banco(client):
    payload = {"nome": "Produto 1", "preco": 10.5, "estoque": 5, "ativo": True}
    response = client.post("/produtos", json=payload)
    assert response.status_code == 201
    produto_id = response.json()["id"]

    get_response = client.get(f"/produtos/{produto_id}")
    assert get_response.status_code == 200
    assert get_response.json()["nome"] == "Produto 1"

def test_criar_produto_aparece_na_listagem(client, produto_existente):
    response = client.get("/produtos")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["id"] == produto_existente["id"]

def test_buscar_produto_por_id_sucesso(client, produto_existente):
    produto_id = produto_existente["id"]
    response = client.get(f"/produtos/{produto_id}")
    assert response.status_code == 200
    assert response.json()["id"] == produto_id

def test_buscar_produto_inexistente_retorna_404(client):
    response = client.get("/produtos/9999")
    assert response.status_code == 404

def test_deletar_produto_retorna_204(client, produto_existente):
    produto_id = produto_existente["id"]
    response = client.delete(f"/produtos/{produto_id}")
    assert response.status_code == 204

def test_deletar_produto_confirma_remocao_com_get(client, produto_existente):
    produto_id = produto_existente["id"]
    client.delete(f"/produtos/{produto_id}")
    response = client.get(f"/produtos/{produto_id}")
    assert response.status_code == 404

def test_deletar_produto_inexistente_retorna_404(client):
    response = client.delete("/produtos/9999")
    assert response.status_code == 404

@pytest.mark.parametrize(
    "payload",
    [
        {"nome": "", "preco": 10.0},
        {"nome": "Produto", "preco": 0},
        {"nome": "Produto", "preco": -5.0},
        {"nome": None, "preco": 10.0},
    ],
)
def test_payloads_invalidos_retornam_422(client, payload):
    response = client.post("/produtos", json=payload)
    assert response.status_code == 422

def test_banco_isolado_entre_execucoes(client):
    response = client.get("/produtos")
    assert response.status_code == 200
    assert response.json() == []

def test_criar_produto_aplica_valores_padrao(client):
    payload = {"nome": "Produto Default", "preco": 50.0}
    response = client.post("/produtos", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["estoque"] == 0
    assert data["ativo"] is True
