# Fase 1 · Heurísticas de análise de projeto

Objetivo: descobrir, só por evidência em arquivo, linguagem, framework, banco, entry point, endpoints, domínio e arquitetura. Leia nesta ordem: manifesto → entry point → registro de rotas → handlers → camada de dados.

## 1. Linguagem e gerenciador de pacotes

| Sinal (arquivo presente na raiz) | Linguagem | Onde ler a versão |
|---|---|---|
| `requirements.txt`, `pyproject.toml`, `Pipfile`, `setup.py`, `*.py` | Python | `python_requires`, `.python-version`, imagem do `Dockerfile` |
| `package.json` (+ `package-lock.json`, `yarn.lock`, `pnpm-lock.yaml`) | JavaScript/Node.js | `engines.node`, `.nvmrc`, imagem do `Dockerfile` |
| `tsconfig.json` ou `*.ts` | TypeScript | idem Node.js |
| `go.mod` | Go | diretiva `go` |
| `pom.xml`, `build.gradle(.kts)` | Java/Kotlin | `maven.compiler.release`, `jvmToolchain` |
| `Gemfile` | Ruby | `ruby` no Gemfile |
| `composer.json` | PHP | `require.php` |
| `*.csproj` | C# | `TargetFramework` |

Se houver mais de um, a linguagem principal é a do arquivo que o entry point executa.

## 2. Framework web

| Sinal no manifesto | Sinal no código | Framework |
|---|---|---|
| `flask` | `Flask(__name__)`, `@app.route`, `Blueprint`, `add_url_rule` | Flask |
| `fastapi` | `FastAPI()`, `@app.get`, `APIRouter` | FastAPI |
| `django` | `urls.py`, `INSTALLED_APPS`, `manage.py` | Django |
| `express` | `require('express')`, `express()`, `app.get/post`, `express.Router()` | Express |
| `@nestjs/core` | `@Controller`, `@Module` | NestJS |
| `fastify`, `koa`, `hapi` | `fastify()`, `new Koa()` | o respectivo |
| `spring-boot-starter-web` | `@RestController` | Spring Boot |
| `gin-gonic/gin`, `labstack/echo` | `gin.Default()`, `echo.New()` | Gin / Echo |

Registre a versão **declarada** (ex.: `flask==3.1.1`, `"express": "^4.18.2"`). Se o lockfile fixar outra, cite ambas.

## 3. Banco de dados e persistência

| Sinal | Banco / camada |
|---|---|
| `import sqlite3`, `sqlite3.connect(`, `require('sqlite3')`, `new sqlite3.Database(` | SQLite com driver cru |
| `':memory:'` | SQLite em memória (estado perdido ao reiniciar) |
| `flask_sqlalchemy`, `SQLAlchemy()`, `db.Model`, `sqlalchemy` | ORM SQLAlchemy (verifique a versão: 2.x muda APIs) |
| URI `sqlite:///`, `postgresql://`, `mysql://` em config ou código | banco alvo |
| `psycopg`, `pg`, `mysql2`, `pymongo`, `mongoose`, `prisma`, `sequelize`, `typeorm` | driver/ORM correspondente |

Para mapear tabelas: procure `CREATE TABLE`, `__tablename__`, classes que herdam de `Model`, schemas do ORM ou migrations. Para cada tabela registre quem cria (script, ORM, migração) e se há seed automático no boot.

## 4. Entry point

Ordem de busca: `scripts.start`/`main` do `package.json`; `CMD`/`ENTRYPOINT` do `Dockerfile`; arquivo com `if __name__ == "__main__":` ou `app.run(`; `app.listen(`; `manage.py`; `uvicorn.run(`. O entry point é o arquivo que cria a aplicação e registra as rotas.

## 5. Inventário de endpoints

Conte cada par **método + caminho**:

- Flask: `@app.route(path, methods=[...])` (sem `methods` = GET), `@bp.route`, `@bp.get/post/...`, `app.add_url_rule(path, ..., methods=[...])`; some o `url_prefix` de `register_blueprint`.
- Express: `app.<verbo>(path)`, `router.<verbo>(path)` somado ao prefixo de `app.use(prefix, router)`.
- Outros: decorators/anotações de rota equivalentes.

Endpoints administrativos ou de manutenção (`/admin`, `/reset`, `/query`, `/debug`) entram no inventário e são marcados para revisão de segurança.

## 6. Contagem de arquivos e linhas

- Conte apenas código-fonte da aplicação: extensões da linguagem principal (`.py`, `.js`, `.ts`, ...).
- Exclua: `node_modules/`, `venv/`, `.venv/`, `__pycache__/`, `dist/`, `build/`, `.git/`, `.agents/`, `.claude/`, lockfiles, bancos (`*.db`), arquivos de teste e documentação.
- Inclua scripts de seed e `__init__.py` (mesmo vazios) e informe-os separadamente quando forem triviais.
- Linhas: total de linhas dos arquivos contados (`~` indica arredondamento).

## 7. Classificação da arquitetura

| Evidência | Classificação |
|---|---|
| Rotas, SQL, regras e configuração em 1–4 arquivos sem pastas de camada; um arquivo concentra vários domínios | **Monolítica sem camadas** |
| Uma classe/objeto abre conexão, cria schema, registra rotas e implementa regras (`*Manager`, `*Service` único, `App` com tudo) | **God Class / Monolito em classe única** |
| Pastas `models/`, `routes/`, `services/`, `utils/` existem, mas rotas contêm consultas, validação e regras | **Parcialmente em camadas** |
| Rotas só delegam; controllers orquestram; models encapsulam dados; config isolada | **MVC / em camadas** |

Justifique a classificação com 1–2 evidências (`arquivo:linha`).

## 8. Domínio

Deduza o domínio pelos nomes de tabelas, rotas e mensagens (ex.: `produtos`, `pedidos`, `usuarios` → e-commerce; `courses`, `enrollments`, `payments` → LMS com checkout; `tasks`, `categories` → gerenciador de tarefas). Liste as entidades principais.

## 9. Contratos a preservar

Anote, para usar na Fase 3: formato JSON de resposta (envelope, nomes de campo), códigos de status, formatos de data, mensagens de erro consumidas por clientes e estado que precisa sobreviver a reinício. Arquivos `*.http`, coleções Postman, testes e README são fontes de contratos.
