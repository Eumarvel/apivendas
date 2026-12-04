# API de Vendas — FastAPI + PostgreSQL

API REST para autenticação, clientes, produtos e registro de vendas com baixa transacional de estoque.

## Requisitos
- Python 3.11+
- Docker e Docker Compose
- PostgreSQL (ou use o serviço do `docker-compose.yml`)

## 1. Preparar ambiente

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Linux/macOS:
source .venv/bin/activate

pip install -r requirements.txt
```

## 2. Configurar variáveis

```bash
# Windows:
copy .env.example .env
# Linux/macOS:
cp .env.example .env
```

Edite `SECRET_KEY` com uma chave aleatória forte. Para gerar uma:
```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

## 3. Subir PostgreSQL

```bash
docker compose up -d db
```

A configuração padrão do `.env.example` corresponde ao banco criado pelo Compose.

## 4. Executar API

```bash
uvicorn app.main:app --reload
```

- Swagger: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- Health: http://127.0.0.1:8000/health

## Fluxo de teste no Swagger

1. `POST /api/v1/auth/register`: crie usuário com nome, e-mail e senha (mínimo 8 caracteres).
2. `POST /api/v1/auth/login`: informe o e-mail no campo `username` e a senha. Copie o `access_token`.
3. Clique em **Authorize** e informe o token. O Swagger adiciona `Bearer`.
4. Cadastre cliente em `POST /api/v1/customers/`.
5. Cadastre produto em `POST /api/v1/products/` com `sku`, `price` e `stock`.
6. Registre venda em `POST /api/v1/sales/`, usando o ID do cliente e os produtos/quantidades.

Exemplo de corpo para venda:
```json
{
  "customer_id": 1,
  "items": [
    {"product_id": 1, "quantity": 2}
  ]
}
```

## Endpoints

| Método | Endpoint | Ação |
|---|---|---|
| POST | `/api/v1/auth/register` | Registrar usuário |
| POST | `/api/v1/auth/login` | Autenticar e emitir JWT |
| GET | `/api/v1/auth/me` | Usuário autenticado |
| POST/GET | `/api/v1/customers/` | Criar/listar clientes |
| GET/PUT/DELETE | `/api/v1/customers/{id}` | Consultar/editar/excluir cliente |
| POST/GET | `/api/v1/products/` | Criar/listar produtos |
| GET/PUT/DELETE | `/api/v1/products/{id}` | Consultar/editar/desativar produto |
| POST/GET | `/api/v1/sales/` | Registrar/listar vendas |
| GET | `/api/v1/sales/{id}` | Consultar venda |

## Regras implementadas
- Senhas armazenadas com hash bcrypt; nunca em texto puro.
- JWT para proteger rotas de negócio.
- Validação de payloads com Pydantic.
- Valores monetários com `Decimal` e `NUMERIC(12,2)`.
- Venda e baixa de estoque na mesma transação.
- Bloqueio de linha (`SELECT ... FOR UPDATE`) durante a venda para reduzir risco de venda concorrente do mesmo estoque.
- Paginação limitada a 100 itens por requisição.
- Exclusão lógica de produtos via `is_active=false`.

## Observações para produção
Este projeto é uma base funcional, mas antes de produção:
- Desative `AUTO_CREATE_TABLES` e gerencie o schema com migrações Alembic.
- Use segredo JWT forte em secret manager e HTTPS.
- Configure CORS apenas para domínios confiáveis.
- Adicione autorização por papéis/permissões, rate limiting, logs estruturados e monitoramento.
- Defina política de cancelamento/estorno de venda com devolução de estoque e trilha de auditoria.
- Adicione testes automatizados e pipeline CI/CD.
- Não use as credenciais padrão do Docker em ambientes reais.
