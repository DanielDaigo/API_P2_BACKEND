# API de Gerenciamento de Produtos

Esta é uma API REST de gerenciamento de produtos usando FastAPI, SQLAlchemy, Pydantic, PostgreSQL (via Docker) e Pytest para testes.

## Tecnologias

- FastAPI
- SQLAlchemy
- Pydantic
- PostgreSQL
- Docker Compose
- Pytest

## Executando os Testes

Para testar a aplicação, primeiro você precisa subir o banco de dados de teste via Docker:

```bash
docker-compose up -d db_test
```

Exporte a variável de ambiente apontando para o banco de teste:

No Linux/macOS:
```bash
export DATABASE_URL="postgresql://postgres:postgres@localhost:5433/ecommerce_test"
```

No Windows PowerShell:
```powershell
$env:DATABASE_URL="postgresql://postgres:postgres@localhost:5433/ecommerce_test"
```

Em seguida, rode os testes com o pytest:
```bash
pytest -v
```

Ou com cobertura de testes:
```bash
pytest --cov=main --cov-report=term-missing -v
```

Comando único sugerido:

Linux/macOS:
```bash
docker-compose up -d db_test && pytest --cov=main -v
```

Windows PowerShell:
```powershell
docker-compose up -d db_test ; pytest --cov=main -v
```

## Saída Esperada do Pytest

Ao executar os testes com cobertura de código (`pytest --cov=main -v`), a saída esperada deve ser semelhante a esta:

```text
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.0.3, pluggy-1.6.0
cachedir: .pytest_cache
rootdir: C:\Users\danie\Resilio Sync\Engenharia de Software\5º Período\Laboratório de Programação Back End\Prova P2
configfile: pytest.ini
testpaths: tests
plugins: anyio-4.13.0, cov-7.1.0
collecting ... collected 14 items

tests/test_produtos.py::test_listar_produtos_com_banco_vazio PASSED      [  7%]
tests/test_produtos.py::test_criar_produto_persiste_no_banco PASSED      [ 14%]
tests/test_produtos.py::test_criar_produto_aparece_na_listagem PASSED    [ 21%]
tests/test_produtos.py::test_buscar_produto_por_id_sucesso PASSED        [ 28%]
tests/test_produtos.py::test_buscar_produto_inexistente_retorna_404 PASSED [ 35%]
tests/test_produtos.py::test_deletar_produto_retorna_204 PASSED          [ 42%]
tests/test_produtos.py::test_deletar_produto_confirma_remocao_com_get PASSED [ 50%]
tests/test_produtos.py::test_deletar_produto_inexistente_retorna_404 PASSED [ 57%]
tests/test_produtos.py::test_payloads_invalidos_retornam_422[payload0] PASSED [ 64%]
tests/test_produtos.py::test_payloads_invalidos_retornam_422[payload1] PASSED [ 71%]
tests/test_produtos.py::test_payloads_invalidos_retornam_422[payload2] PASSED [ 78%]
tests/test_produtos.py::test_payloads_invalidos_retornam_422[payload3] PASSED [ 85%]
tests/test_produtos.py::test_banco_isolado_entre_execucoes PASSED        [ 92%]
tests/test_produtos.py::test_criar_produto_aplica_valores_padrao PASSED  [100%]

=============================== tests coverage ================================
______________ coverage: platform win32, python 3.12.10-final-0 _______________

Name      Stmts   Miss  Cover
-----------------------------
main.py      73      5    93%
-----------------------------
TOTAL        73      5    93%
======================== 14 passed, 1 warning in 0.38s ========================
```

## Isolamento dos testes

O framework de testes implementa fixtures no `conftest.py` que usam `yield`. Antes de cada teste, o schema do banco é criado do zero, e após o término do teste (não importa o resultado), o banco tem suas tabelas excluídas (`drop_all`). Isso garante um isolamento completo e evita que a execução de um teste afete o resultado de outro.
