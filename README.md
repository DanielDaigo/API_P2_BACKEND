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

## Isolamento dos testes

O framework de testes implementa fixtures no `conftest.py` que usam `yield`. Antes de cada teste, o schema do banco é criado do zero, e após o término do teste (não importa o resultado), o banco tem suas tabelas excluídas (`drop_all`). Isso garante um isolamento completo e evita que a execução de um teste afete o resultado de outro.
