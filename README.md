# Grade Inteligente UnB

Base funcional full-stack com Django + DRF (API) e Next.js + TypeScript (web), rodando com Docker Compose.

## Requisitos
- Docker Desktop
- Docker Compose

## Subir projeto
```bash
docker compose up --build
```

## URLs
- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- Health: http://localhost:8000/health

## Atualizar base de disciplinas
Com os containers no ar:
```bash
docker compose exec api python manage.py updatedb -a
```

### Fontes suportadas no `updatedb`
- `--source sigaa` (padrao): tenta scraping real da UnB via SIGAA.
- `--source sigaa-browser`: usa navegador automatizado (Playwright/Chromium) para extrair do SIGAA.
- `--source json-url --source-url <URL>`: importa de JSON remoto (schema padrao do projeto, ideal para integrar export da SuaGradeUnB).
- `--source sample`: dados locais de exemplo.

Exemplos:
```bash
# SIGAA (real) - periodo atual
docker compose exec api python manage.py updatedb -a --source sigaa --year 2026 --period 1

# SIGAA com navegador real (mais robusto contra bloqueios de sessao)
docker compose exec api python manage.py updatedb -a --source sigaa-browser --year 2026 --period 1

# SIGAA com limite de departamentos (debug)
docker compose exec api python manage.py updatedb -a --source sigaa --year 2026 --period 1 --max-departments 10

# JSON remoto
docker compose exec api python manage.py updatedb -a --source json-url --source-url https://exemplo.com/unb-offerings.json
```

Observacao: se o SIGAA bloquear a consulta automatica no ambiente, o comando usa fallback para `sample` por padrao. Use `--no-fallback` para falhar explicitamente.

## Endpoints disponiveis
- `GET /health`
- `GET /disciplines?search=...`
- `GET /disciplines/{id}/classes`
- `POST /schedule/check-conflicts`

## Estrutura
- `api/`: Django + DRF
- `web/`: Next.js + TypeScript
- `docker-compose.yml`: orquestracao local
