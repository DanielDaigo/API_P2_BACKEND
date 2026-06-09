# Plano de Implementação — API de Gerenciamento de Produtos

## 1. Objetivo

Implementar uma API REST de gerenciamento de produtos para um pequeno e-commerce, usando:

- **FastAPI**
- **SQLAlchemy ORM**
- **Pydantic**
- **PostgreSQL via Docker Compose**
- **Pytest + TestClient**
- **Fixtures com `yield` para isolamento de testes**

O projeto deve cumprir todos os requisitos descritos em `tarefa.md`, incluindo endpoints, testes, Docker Compose, fixtures e documentação em `README.md`.

> Observação: caso o repositório final precise seguir exatamente a estrutura exigida em `tarefa.md`, este `plan.md` deve ser usado apenas como guia ou removido antes da entrega.

---

## 2. Estrutura Final do Projeto

O projeto deve seguir a estrutura abaixo:

```text
seu_repositorio/
├── main.py
├── conftest.py
├── requirements.txt
├── docker-compose.yml
├── Dockerfile
├── pytest.ini
├── README.md
└── tests/
    ├── __init__.py
    └── test_produtos.py
```

---

## 3. Stack Tecnológica

| Tecnologia | Uso |
| --- | --- |
| FastAPI | Framework principal da API |
| SQLAlchemy ORM | Modelagem e persistência dos dados |
| Pydantic | Validação de entrada e schemas de saída |
| PostgreSQL | Banco de dados real via Docker |
| Docker Compose | Orquestração dos bancos de desenvolvimento e teste |
| Pytest | Suíte de testes |
| TestClient | Testes HTTP da API |
| pytest-cov | Cobertura de testes |

---

## 4. Etapas de Implementação

### 4.1. Criar o ambiente do projeto

Criar os arquivos obrigatórios:

```text
main.py
conftest.py
requirements.txt
docker-compose.yml
Dockerfile
pytest.ini
README.md
tests/__init__.py
tests/test_produtos.py
```

Instalar as dependências necessárias:

```bash
pip install fastapi sqlalchemy psycopg2-binary pydantic pytest httpx pytest-cov uvicorn
```

---

### 4.2. Criar o `requirements.txt`

O arquivo `requirements.txt` deve conter, no mínimo:

```txt
fastapi
uvicorn[standard]
sqlalchemy
psycopg2-binary
pydantic
pytest
httpx
pytest-cov
```

---

### 4.3. Criar o `pytest.ini`

Configurar o Pytest para encontrar os testes corretamente:

```ini
[pytest]
testpaths = tests
addopts = -v
```

> Usar `-v` aqui em vez de `-q` garante que a saída documentada no README (exigida pela tarefa) apareça automaticamente ao rodar `pytest`, sem precisar passar a flag manualmente toda vez.

---

## 5. Implementação do Banco com Docker Compose

### 5.1. Serviços obrigatórios

O arquivo `docker-compose.yml` deve conter dois serviços PostgreSQL separados:

1. `db_dev`
   - Porta local: `5432`
   - Banco de desenvolvimento
   - Deve usar volume nomeado

2. `db_test`
   - Porta local: `5433`
   - Banco exclusivo para testes
   - Não deve usar volume persistente

### 5.2. Healthcheck

Ambos os serviços devem ter `healthcheck` configurado usando `pg_isready`.

Exemplo de configuração esperada:

```yaml
services:
  db_dev:
    image: postgres:16-alpine
    container_name: produtos_db_dev
    environment:
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
      POSTGRES_DB: ecommerce_dev
    ports:
      - "5432:5432"
    volumes:
      - postgres_dev_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres -d ecommerce_dev"]
      interval: 5s
      timeout: 5s
      retries: 10

  db_test:
    image: postgres:16-alpine
    container_name: produtos_db_test
    environment:
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
      POSTGRES_DB: ecommerce_test
    ports:
      - "5433:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres -d ecommerce_test"]
      interval: 5s
      timeout: 5s
      retries: 10

volumes:
  postgres_dev_data:
```

### 5.3. Variável de ambiente para testes

Para rodar os testes contra o banco de teste, usar:

```bash
export DATABASE_URL="postgresql://postgres:postgres@localhost:5433/ecommerce_test"
```

Ou, no Windows com PowerShell:

```powershell
$env:DATABASE_URL="postgresql://postgres:postgres@localhost:5433/ecommerce_test"
```

---

## 6. Implementação da API — `main.py`

### 6.1. Configuração do banco

O arquivo `main.py` deve:

- Ler `DATABASE_URL` com `os.getenv`
- Criar o `engine` do SQLAlchemy
- Criar `SessionLocal`
- Criar `Base`
- Não usar SQLite em memória
- Não usar dicionário Python no lugar do banco

Exemplo de comportamento esperado:

```python
DATABASE_URL = os.getenv("DATABASE_URL")
```

---

### 6.2. Modelo `Produto`

Criar o modelo SQLAlchemy `Produto` com os campos:

| Campo | Tipo | Regra |
| --- | --- | --- |
| `id` | `Integer` | Primary Key, autoincrement |
| `nome` | `String` | Obrigatório, não vazio |
| `preco` | `Float` | Obrigatório, maior que zero |
| `estoque` | `Integer` | Padrão `0` |
| `ativo` | `Boolean` | Padrão `True` |

---

### 6.3. Schemas Pydantic

Criar schemas para entrada e saída.

#### Entrada

```python
from pydantic import BaseModel, field_validator

class ProdutoCreate(BaseModel):
    nome: str
    preco: float
    estoque: int = 0
    ativo: bool = True

    @field_validator("nome")
    @classmethod
    def nome_nao_pode_ser_vazio(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("nome não pode ser vazio")
        return v

    @field_validator("preco")
    @classmethod
    def preco_deve_ser_positivo(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("preco deve ser maior que zero")
        return v
```

> **Atenção:** o Pydantic **não** rejeita strings vazias nem floats negativos por padrão. Sem esses `@field_validator`, os payloads `{"nome": "", "preco": 10.0}` e `{"nome": "X", "preco": -5.0}` passariam silenciosamente, e o teste parametrizado que espera `422` falharia.

#### Saída

```python
class ProdutoOut(BaseModel):
    id: int
    nome: str
    preco: float
    estoque: int
    ativo: bool

    model_config = ConfigDict(from_attributes=True)
```

---

### 6.4. Dependency Injection

Criar a função `get_db`:

```python
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

Os endpoints devem usar:

```python
db: Session = Depends(get_db)
```

---

### 6.5. Endpoints obrigatórios

Implementar os seguintes endpoints:

| Método | Rota | Status esperado | Comportamento |
| --- | --- | --- | --- |
| `GET` | `/produtos` | `200` | Retorna lista de produtos |
| `POST` | `/produtos` | `201` | Cria produto e retorna com `id` |
| `GET` | `/produtos/{id}` | `200 / 404` | Retorna produto ou erro |
| `DELETE` | `/produtos/{id}` | `204 / 404` | Remove produto ou erro |

### 6.6. Erros

Usar `HTTPException` com os status corretos:

- Produto não encontrado: `404`
- Payload inválido: FastAPI/Pydantic retorna `422` automaticamente

---

## 7. Implementação das Fixtures — `conftest.py`

### 7.1. Fixture `client`

> **Importante — engine isolado:** o `conftest.py` deve criar seu **próprio engine** apontando explicitamente para o banco de teste (`localhost:5433`), em vez de reutilizar o engine importado de `main.py`. Importar o engine de `main.py` cria uma dependência de ordem: o `DATABASE_URL` precisa estar setado *antes* do import, o que é frágil. Crie um engine dedicado no `conftest.py`:
>
> ```python
> import os
> from sqlalchemy import create_engine
> from sqlalchemy.orm import sessionmaker
>
> TEST_DATABASE_URL = os.getenv(
>     "DATABASE_URL",
>     "postgresql://postgres:postgres@localhost:5433/ecommerce_test"
> )
>
> assert TEST_DATABASE_URL is not None and "5433" in TEST_DATABASE_URL, (
>     "DATABASE_URL não configurada ou aponta para o banco errado. "
>     "Execute: export DATABASE_URL='postgresql://postgres:postgres@localhost:5433/ecommerce_test'"
> )
>
> test_engine = create_engine(TEST_DATABASE_URL)
> TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
> ```
>
> O `assert` garante uma mensagem de erro legível caso alguém rode `pytest` sem exportar a variável, em vez de um traceback confuso do SQLAlchemy.

A fixture `client` deve:

1. Criar as tabelas com:

```python
Base.metadata.create_all(bind=test_engine)  # engine do conftest.py, não de main.py
```

2. Substituir a dependency `get_db` usando:

```python
app.dependency_overrides[get_db] = override_get_db
```

onde `override_get_db` usa `TestingSessionLocal` (criado no `conftest.py`).

3. Fazer `yield` do `TestClient(app)`

4. Remover as tabelas no teardown com:

```python
Base.metadata.drop_all(bind=test_engine)  # engine do conftest.py, não de main.py
```

5. Limpar os overrides:

```python
app.dependency_overrides.clear()
```

### 7.2. Fixture `produto_existente`

A fixture auxiliar `produto_existente` deve:

- Depender da fixture `client`
- Criar um produto via `POST /produtos`
- Retornar o JSON do produto criado
- Garantir que o teste não dependa de outro teste

Exemplo de comportamento esperado:

```python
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
```

---

## 8. Suíte de Testes — `tests/test_produtos.py`

A suíte deve conter, no mínimo, 10 funções de teste.

### 8.1. Lista de testes obrigatórios

| Nº | Nome sugerido | Cenário | Status esperado |
| --- | --- | --- | --- |
| 1 | `test_listar_produtos_com_banco_vazio` | Banco vazio retorna lista vazia | `200` |
| 2 | `test_criar_produto_persiste_no_banco` | Cria produto via `POST` e confirma persistência com `GET /produtos/{id}` — **não** abre sessão SQLAlchemy direta; usa o endpoint de busca para garantir que o dado foi realmente salvo | `201 / 200` |
| 3 | `test_criar_produto_aparece_na_listagem` | Produto criado aparece em `GET /produtos` | `200` |
| 4 | `test_buscar_produto_por_id_sucesso` | Busca produto existente por ID | `200` |
| 5 | `test_buscar_produto_inexistente_retorna_404` | Busca ID que não existe | `404` |
| 6 | `test_deletar_produto_retorna_204` | Remove produto existente | `204` |
| 7 | `test_deletar_produto_confirma_remocao_com_get` | Remove produto e confirma com `GET` subsequente | `204 / 404` |
| 8 | `test_deletar_produto_inexistente_retorna_404` | Remove ID inexistente | `404` |
| 9 | `test_payloads_invalidos_retornam_422` | Teste parametrizado com payloads inválidos | `422` |
| 10 | `test_banco_isolado_entre_execucoes` | Verifica que cada teste começa com banco limpo | `200` |
| 11 | `test_criar_produto_aplica_valores_padrao` | Cria produto sem estoque e ativo, verificando defaults | `201` |

---

### 8.2. Teste parametrizado obrigatório

Usar `@pytest.mark.parametrize`.

Exemplos de payloads inválidos:

```python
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
```

---

## 9. Estratégia de Isolamento dos Testes

O isolamento deve funcionar da seguinte forma:

1. Cada teste usa a fixture `client`.
2. Antes do teste, a fixture cria as tabelas no banco PostgreSQL de teste.
3. A dependency `get_db` é substituída por uma versão compatível com o ambiente de teste.
4. O teste executa contra o banco real PostgreSQL, não contra SQLite ou dicionário.
5. Após o teste, a fixture remove as tabelas com `Base.metadata.drop_all`.
6. Nenhum teste depende de dados criados por outro teste.
7. A fixture `produto_existente` cria seus próprios dados sempre que necessário.

Isso garante que os testes passem independentemente da ordem de execução.

---

## 10. Comandos de Execução

### 10.1. Subir apenas o banco de teste

```bash
docker-compose up -d db_test
```

Ou, em versões mais novas do Docker Compose:

```bash
docker compose up -d db_test
```

### 10.2. Verificar se o banco está saudável

```bash
docker-compose ps
```

ou:

```bash
docker compose ps
```

O serviço `db_test` deve aparecer como saudável.

### 10.3. Exportar a variável de ambiente

Linux/macOS:

```bash
export DATABASE_URL="postgresql://postgres:postgres@localhost:5433/ecommerce_test"
```

Windows PowerShell:

```powershell
$env:DATABASE_URL="postgresql://postgres:postgres@localhost:5433/ecommerce_test"
```

### 10.4. Rodar os testes

```bash
pytest -v
```

Com parada no primeiro erro:

```bash
pytest -v -x
```

### 10.5. Rodar com cobertura

```bash
pytest --cov=main --cov-report=term-missing -v
```

### 10.6. Comando final de verificação

```bash
docker-compose up -d db_test && pytest --cov=main -v
```

Ou:

```bash
docker compose up -d db_test && pytest --cov=main -v
```

---

## 11. Implementação do `README.md`

O `README.md` deve conter:

1. Instruções para subir o banco de teste com Docker.
2. Comando exato para executar os testes.
3. Saída esperada do Pytest.
4. Explicação breve do isolamento entre testes.

### 11.1. Exemplo de saída esperada

```text
============================= test session starts ==============================
collected 11 items

tests/test_produtos.py ...........                                       [100%]

============================== 11 passed in 1.23s ==============================
```

---

## 12. Implementação do `Dockerfile`

O `Dockerfile` deve permitir subir a API em container.

Exemplo:

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

## 13. Matriz de Rastreabilidade dos Requisitos

| Requisito de `tarefa.md` | Onde será atendido |
| --- | --- |
| FastAPI como framework principal | `main.py` |
| SQLAlchemy ORM | `main.py` |
| Pydantic para validação | `main.py` — com `@field_validator` para `nome` e `preco` |
| `DATABASE_URL` via `os.getenv` | `main.py` e `conftest.py` (com assert de segurança) |
| `Depends(get_db)` | `main.py` |
| `HTTPException` com `404` | `main.py` |
| Dois serviços PostgreSQL | `docker-compose.yml` |
| Porta `5432` para dev | `docker-compose.yml` |
| Porta `5433` para teste | `docker-compose.yml` |
| Healthcheck nos bancos | `docker-compose.yml` |
| Volume apenas no dev | `docker-compose.yml` |
| Mínimo de 10 testes | `tests/test_produtos.py` |
| Teste parametrizado com `422` | `tests/test_produtos.py` |
| Fixture `client` com `yield` | `conftest.py` |
| `create_all` e `drop_all` | `conftest.py` — usando `test_engine` dedicado |
| `dependency_overrides` | `conftest.py` |
| Fixture `produto_existente` | `conftest.py` |
| README com instruções | `README.md` |
| Sem SQLite em memória | `main.py` e `conftest.py` |
| Testes independentes da ordem | `conftest.py` e fixtures |

---

## 14. Critérios de Aceite

O projeto estará correto quando:

- Todos os endpoints responderem corretamente.
- `POST /produtos` retornar `201`.
- `GET /produtos/{id}` retornar `404` para ID inexistente.
- `DELETE /produtos/{id}` retornar `204` para produto existente.
- `DELETE /produtos/{id}` retornar `404` para ID inexistente.
- Os schemas Pydantic usam `@field_validator` para rejeitar `nome` vazio e `preco <= 0`.
- Payloads inválidos retornarem `422`.
- Os testes usarem PostgreSQL via Docker.
- O banco de teste não usar volume persistente.
- A fixture `client` usar `yield`.
- A fixture `client` usar `create_all` e `drop_all`.
- A fixture `client` usar `app.dependency_overrides`.
- A suíte tiver pelo menos 10 funções de teste.
- Houver pelo menos um teste parametrizado.
- Houver pelo menos um teste validando isolamento.
- O README estiver claro e funcional.
- A cobertura estiver acima de 85%.

---

## 15. Plano de Commits Sugerido

Para evitar entrega sem histórico de commits, usar uma sequência como:

```bash
git init
git add .
git commit -m "Initial project structure"
```

Depois:

```bash
git add main.py requirements.txt pytest.ini
git commit -m "Implement FastAPI product API"
```

```bash
git add docker-compose.yml Dockerfile
git commit -m "Add PostgreSQL Docker services"
```

```bash
git add conftest.py tests/
git commit -m "Add isolated pytest suite"
```

```bash
git add README.md
git commit -m "Add README instructions"
```

---

## 16. Checklist Final Antes da Entrega

Antes de entregar, verificar:

```bash
docker-compose up -d db_test
pytest --cov=main -v
```

Confirmar:

- [ ] O `conftest.py` usa um `test_engine` próprio apontando para a porta `5433`.
- [ ] O `conftest.py` tem assert com mensagem clara se `DATABASE_URL` não estiver configurada.
- [ ] O `pytest.ini` usa `addopts = -v`.
- [ ] Os schemas Pydantic têm `@field_validator` para `nome` e `preco`.
- [ ] O serviço `db_test` está saudável.
- [ ] Nenhum teste usa SQLite em memória.
- [ ] Nenhum teste usa dicionário como banco.
- [ ] Existem pelo menos 10 funções de teste.
- [ ] Existe teste parametrizado com `@pytest.mark.parametrize`.
- [ ] Existe teste de isolamento.
- [ ] A fixture `client` usa `yield`.
- [ ] A fixture `client` usa `create_all`.
- [ ] A fixture `client` usa `drop_all`.
- [ ] A fixture `client` usa `app.dependency_overrides`.
- [ ] O banco de teste não possui volume persistente.
- [ ] O `README.md` contém instruções completas.
- [ ] A cobertura está acima de 85%.
- [ ] O repositório possui histórico de commits.