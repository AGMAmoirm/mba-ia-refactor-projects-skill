# Auditoria e refatoração arquitetural com a skill `refactor-arch`

Skill de 3 fases (análise → auditoria com confirmação `[y/n]` → refatoração MVC validada) aplicada a três APIs legadas: duas em Python/Flask e uma em Node.js/Express. A skill foi construída e executada originalmente com Codex (convenção `.agents/skills/`) e é idêntica nos três projetos.

- Skill: [`code-smells-project/.agents/skills/refactor-arch/`](code-smells-project/.agents/skills/refactor-arch/SKILL.md) (cópias byte a byte em `ecommerce-api-legacy/` e `task-manager-api/`)
- Relatórios da Fase 2: [reports/audit-project-1.md](reports/audit-project-1.md) · [audit-project-2.md](reports/audit-project-2.md) · [audit-project-3.md](reports/audit-project-3.md)
- Evidência de execução das Fases 1 e 2: [reports/execucao-2026-12-21/](reports/execucao-2026-12-21/)
- Ensaios HTTP: [antes da refatoração](reports/antes.log) · [depois da refatoração](reports/depois.log) · [cenários](tests/contracts.py)

## Análise Manual

Feita por leitura do código da base oficial `6d1ce62` (antes da refatoração); as linhas referem-se a essa base. Os achados servem de gabarito para calibrar o catálogo: a reexecução da Fase 2 em 2026-12-21 encontrou todos eles (ver os relatórios em `reports/`).

### code-smells-project (Python/Flask, e-commerce)

| Severidade | Local | Problema | Por que importa |
|---|---|---|---|
| CRITICAL | `app.py:7`, `controllers.py:289` | `SECRET_KEY` literal no código e devolvida pelo `/health` | Quem lê o repositório ou chama `/health` consegue assinar sessões em nome da aplicação. |
| CRITICAL | `models.py:109-111` (e todo `models.py`) | SQL montado por concatenação, inclusive no login | Um e-mail como `' OR '1'='1` entra sem senha; a busca e o cadastro permitem ler ou alterar qualquer tabela. |
| CRITICAL | `app.py:47-78` | `/admin/reset-db` apaga o banco e `/admin/query` executa SQL do corpo, sem autenticação | Qualquer cliente HTTP destrói ou exfiltra todos os dados com uma requisição. |
| CRITICAL | `models.py:83,99`, `models.py:126-129` | Senha gravada em texto plano e devolvida em `GET /usuarios` | Vazamento direto de credenciais de todos os clientes, inclusive do admin semeado. |
| HIGH | `database.py:4-11` | Conexão SQLite global compartilhada entre threads (`check_same_thread=False`) | Transações de requisições diferentes se misturam; um commit confirma escrita parcial de outra requisição. |
| HIGH | `app.py:8,88` | `DEBUG=True` e `debug=True` em `0.0.0.0` | O debugger do Werkzeug exposto na rede permite execução remota de código. |
| MEDIUM | `models.py:177-200` | N+1: uma consulta por pedido e outra por item | O tempo de listagem cresce com o histórico de pedidos. |
| MEDIUM | `controllers.py` (17 handlers) | `except Exception` devolvendo `str(e)` ao cliente | Mensagens internas (SQL, caminhos) vazam e não há tratamento central de erros. |
| LOW | `models.py:256-262` | Faixas de desconto `10000/5000/1000` e taxas soltas | Regra comercial escondida em literais; mudar uma faixa exige caçar números. |
| LOW | `models.py:187,191` | `cursor2`/`cursor3` | O nome descreve a ordem de criação, não o papel; dificulta entender o N+1. |

### ecommerce-api-legacy (Node.js/Express, LMS com checkout)

| Severidade | Local | Problema | Por que importa |
|---|---|---|---|
| CRITICAL | `src/utils.js:1-7` | Senha do banco (`dbPass`) e chave de gateway `pk_live_` literais | Credenciais de produção versionadas; rotacionar exige deploy e o histórico do Git as mantém. |
| CRITICAL | `src/AppManager.js:45` | Log com número do cartão e chave do gateway | Dados de cartão em log violam PCI DSS e vazam a chave para quem lê os logs. |
| CRITICAL | `src/AppManager.js:4-139` | God Class: abre banco, cria esquema, registra rotas e decide pagamento | Nada é testável isoladamente; qualquer mudança toca a classe inteira. |
| HIGH | `src/AppManager.js:50-61` | Matrícula, pagamento e auditoria em callbacks sem transação | Falha no meio deixa matrícula sem pagamento e distorce o relatório financeiro. |
| HIGH | `src/utils.js:9-15` | `globalCache` e `totalRevenue` mutáveis no módulo | Estado compartilhado invisível e memória crescendo sem limite. |
| MEDIUM | `src/AppManager.js:83-127` | Relatório com consultas por curso e por matrícula (N+1) | 1 + C + 2E consultas por chamada. |
| MEDIUM | `src/AppManager.js:131-137` | Exclusão ignora o erro e deixa matrículas e pagamentos órfãos | Responde sucesso mesmo quando falha e corrompe a integridade referencial. |
| LOW | `src/AppManager.js:29-33` | Variáveis `u`, `e`, `p`, `cid`, `cc` | Fluxo de pagamento difícil de revisar; fácil trocar e-mail por usuário. |
| LOW | `src/AppManager.js:46` | Aprovação por `startsWith("4")` | Regra do gateway simulado escondida em literal. |

### task-manager-api (Python/Flask, gerenciador de tarefas)

| Severidade | Local | Problema | Por que importa |
|---|---|---|---|
| CRITICAL | `services/notification_service.py:9-10`, `app.py:13` | Usuário e senha SMTP e `SECRET_KEY` literais | Credencial de e-mail e chave de assinatura expostas no repositório. |
| CRITICAL | `models/user.py:27-32` | Senha com MD5 sem salt | MD5 é quebrado por tabela em segundos; somado ao item abaixo, o vazamento é imediato. |
| CRITICAL | `models/user.py:16-25` | `to_dict()` devolve o campo `password` | Toda rota de usuário e o login entregam o hash ao cliente. |
| HIGH | `routes/task_routes.py:1-299` | Rotas com ORM, validação e cálculo de atraso; `Task.is_overdue()` existe e não é usado | As camadas existem mas são contornadas; a regra diverge entre endpoints. |
| HIGH | `app.py:34` | `debug=True` em `0.0.0.0` | Debugger exposto na rede. |
| MEDIUM | `routes/task_routes.py:41-57` | `User.query.get`/`Category.query.get` por tarefa (N+1) | Uma listagem de N tarefas faz até 2N consultas extras. |
| MEDIUM | `routes/user_routes.py:29` e mais 15 pontos | `Query.get` (legado no SQLAlchemy 2) e `datetime.utcnow()` (deprecated no Python 3.12) | Avisos hoje e quebra em atualizações; o substituto é `db.session.get` e `datetime.now(timezone.utc)`. |
| MEDIUM | `utils/helpers.py:43-50` | `except:` sem tipo na conversão de datas | Captura até `KeyboardInterrupt` e mascara bugs como "data inválida". |
| LOW | `routes/task_routes.py:96-99` | Limites `3` e `200` literais, embora `utils/helpers.py:112-113` defina as constantes | Duas fontes de verdade para o mesmo limite. |
| LOW | `routes/report_routes.py:24-28` | Variáveis `p1`..`p5` | O leitor precisa decodificar qual prioridade é qual. |

## Construção da Skill

### Estrutura

```
.agents/skills/refactor-arch/
├── SKILL.md                 # prompt das 3 fases, formatos de saída e ponto de pausa [y/n]
└── references/
    ├── analise.md           # Fase 1: heurísticas de linguagem, framework, banco, entry point, endpoints e arquitetura
    ├── catalogo.md          # Fase 2: 21 anti-patterns com sinais de detecção e severidade + tabela de APIs deprecated
    ├── relatorio.md         # Fase 2: template do relatório e checklist de completude
    ├── mvc.md               # Fase 3: responsabilidades por camada, regras de dependência, estruturas-alvo Python e Node
    └── playbook.md          # Fase 3: 15 transformações com código antes/depois em Python e JavaScript
```

### Decisões de design

- **SKILL.md como roteiro, referências como conhecimento.** O `SKILL.md` diz o que fazer em cada fase, quais referências ler (progressive disclosure: a Fase 1 não carrega o catálogo, a Fase 3 não carrega o template) e o formato exato de saída. Os blocos `PHASE 1: PROJECT ANALYSIS`, `ARCHITECTURE AUDIT REPORT` e `PHASE 3: REFACTORING COMPLETE` seguem o exemplo do enunciado.
- **Pausa literal.** A Fase 2 termina com `Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]`. Qualquer resposta diferente de `y`, ou a ausência de resposta, encerra sem alterar arquivos. As Fases 1 e 2 são declaradas somente leitura.
- **Sinais concretos em vez de adjetivos.** Cada anti-pattern lista buscas verificáveis (`app.config["SECRET_KEY"] = "..."`, `execute(` com `+`/f-string, `hashlib.md5(` em senha, consulta dentro de `for`/`forEach`, `debug=True`). O catálogo termina com uma lista do que deve ser verificado explicitamente antes de fechar a Fase 2.
- **Severidade do enunciado.** God Class, credenciais, SQL Injection, exposição de dados, hash fraco e endpoints administrativos abertos são CRITICAL; regra no controller, acoplamento sem DI, estado global, escrita sem transação e debug ligado são HIGH; N+1, validação ausente, captura ampla, duplicação, APIs deprecated e efeitos colaterais no fluxo HTTP são MEDIUM; magic numbers, nomes, `print` e código morto são LOW. A calibração para cima ou para baixo exige justificativa no finding.
- **APIs deprecated com versão.** A tabela do catálogo relaciona uso antigo, versão que o tornou obsoleto e substituto (`datetime.utcnow` → `datetime.now(timezone.utc)`, `Query.get` → `Session.get`, `new Buffer` → `Buffer.from`, `url.parse` → `new URL`, métodos removidos no Express 5, entre outros).
- **Playbook executável.** Cada transformação traz o código antes e depois nas duas linguagens quando faz sentido, e como validar (o que chamar e o que conferir).

### Como a skill ficou agnóstica

- Nenhuma referência cita nomes de arquivos, rotas ou tabelas dos projetos-alvo; os exemplos do playbook são genéricos.
- `analise.md` detecta a stack por manifesto e código (Python, Node, TypeScript, Go, Java, Ruby, PHP, C#) e classifica a arquitetura por evidência (monolito, God Class, parcialmente em camadas, MVC).
- `mvc.md` define a estrutura-alvo por papel e traz a variante Flask e a variante Express, além de regras para projetos já parcialmente organizados (preservar blueprints/routers, mover só o que viola as regras).
- As três cópias são idênticas (mesmo hash MD5 por arquivo). Nenhuma edição foi feita por projeto.

### Desafios e como foram resolvidos

- **A primeira versão do catálogo não encontrava credenciais.** Os relatórios gerados com Codex em `ab2bfe1` (8, 7 e 7 findings) omitiam `SECRET_KEY`, `dbPass`/`pk_live_`, a senha SMTP e o MD5, porque o catálogo só descrevia "literal de credencial" de forma genérica e o playbook era uma tabela de uma linha por caso. O catálogo passou a listar sinais por padrão, e o relatório ganhou um checklist que obriga a verificar AP-01, AP-02, AP-05, AP-11 e AP-16 antes da pergunta `[y/n]`. Reexecutadas as Fases 1 e 2 (ver abaixo), os três relatórios passaram a 20, 16 e 17 findings.
- **Concorrência no LMS.** A conexão SQLite única não pode intercalar duas transações. As operações passam por uma fila serializada (`models/database.js`) e o checkout usa `BEGIN/COMMIT/ROLLBACK`.
- **Estoque na loja.** O pedido verificava o estoque item a item sem somar o mesmo produto repetido. A Fase 3 acumula a quantidade por produto dentro de `BEGIN IMMEDIATE`.
- **Projeto parcialmente organizado.** Em Tarefas, a skill preservou os blueprints como camada de rotas, moveu a lógica para `controllers/` e `services/reports.py` e trocou o cálculo de atraso repetido por `Task.is_overdue()`.

## Resultados

### Findings por severidade (Fase 2 sobre a base `6d1ce62`)

| Projeto | CRITICAL | HIGH | MEDIUM | LOW | Total |
|---|---:|---:|---:|---:|---:|
| code-smells-project | 6 | 5 | 5 | 4 | 20 |
| ecommerce-api-legacy | 5 | 4 | 3 | 4 | 16 |
| task-manager-api | 4 | 4 | 5 | 4 | 17 |

### Antes e depois da estrutura

| Projeto | Antes (base) | Depois |
|---|---|---|
| code-smells-project | `app.py`, `controllers.py`, `models.py`, `database.py` | `app.py` (composition root + error handler), `config.py`, `database.py` (conexão por requisição), `models/{catalogo,usuarios,pedidos}.py`, `controllers/{produtos,usuarios,pedidos,sistema}.py`, `views/routes.py` |
| ecommerce-api-legacy | `src/app.js`, `src/AppManager.js`, `src/utils.js` | `src/app.js` (composition root + middleware de erro), `src/config.js`, `src/routes.js`, `src/controllers/courses.js`, `src/models/{database,userModel,enrollmentModel,reportModel,store}.js` |
| task-manager-api | `routes/*` com toda a lógica; `models/`, `services/`, `utils/` subutilizados | `routes/*` só registram rotas; `controllers/{task,user,report}.py`; `services/reports.py`; `config.py`; error handler em `app.py` |

### Checklist de validação

Legenda: ✅ comprovado · ➖ não aplicável · ⚠️ ver observação.

| Item | Loja | LMS | Tarefas |
|---|---|---|---|
| **Fase 1** · Linguagem detectada corretamente | ✅ Python | ✅ JavaScript/Node.js | ✅ Python |
| Framework detectado corretamente | ✅ Flask 3.1.1 | ✅ Express ^4.18.2 (lock 4.22.1) | ✅ Flask 3.0.0 + Flask-SQLAlchemy 3.1.1 |
| Domínio descrito corretamente | ✅ e-commerce | ✅ LMS com checkout | ✅ Task Manager |
| Número de arquivos condiz com a realidade | ✅ 4 (780 linhas) | ✅ 3 (180 linhas) | ✅ 15 (1158 linhas) |
| **Fase 2** · Relatório segue o template de `relatorio.md` | ✅ | ✅ | ✅ |
| Cada finding tem arquivo e linhas exatos | ✅ | ✅ | ✅ |
| Findings ordenados CRITICAL → LOW | ✅ | ✅ | ✅ |
| Mínimo de 5 findings | ✅ 20 | ✅ 16 | ✅ 17 |
| Detecção de APIs deprecated | ➖ nenhuma ocorrência na base | ➖ nenhuma ocorrência na base | ✅ `Query.get` e `datetime.utcnow` |
| Pausa e pede confirmação antes da Fase 3 | ✅ | ✅ | ✅ |
| **Fase 3** · Estrutura de diretórios MVC | ✅ | ✅ | ✅ |
| Configuração extraída (sem hardcoded) | ✅ `config.py` | ✅ `src/config.js` | ✅ `config.py` |
| Models abstraem os dados | ✅ `models/` | ✅ `src/models/` | ✅ `models/` |
| Views/Routes separadas | ✅ `views/routes.py` | ✅ `src/routes.js` | ✅ `routes/` |
| Controllers concentram o fluxo | ✅ `controllers/` por domínio | ✅ `src/controllers/` | ✅ `controllers/` |
| Error handling centralizado | ✅ `@app.errorhandler` | ✅ middleware `(err, req, res, next)` | ✅ `@app.errorhandler` com rollback |
| Entry point claro | ✅ `app.py` | ✅ `src/app.js` | ✅ `app.py` |
| Aplicação inicia sem erros | ✅ contêiner `healthy` | ✅ contêiner `healthy` | ✅ contêiner `healthy` |
| Endpoints originais respondem | ✅ 23 chamadas | ✅ 7 chamadas | ✅ 23 chamadas |

Fonte dos itens das Fases 1 e 2: [reports/execucao-2026-12-21/](reports/execucao-2026-12-21/). Fonte dos itens da Fase 3: `docker compose up -d --build --wait` e `python3 tests/contracts.py` (saída em [contratos.txt](reports/execucao-2026-12-21/contratos.txt)).

### Evidência de execução

- **Fases 1 e 2 (2026-12-21).** Executadas por Claude Code (modelo Opus 5.5) seguindo o `SKILL.md` atual sobre cópias de `git archive 6d1ce62`, com a skill em `.claude/skills/refactor-arch/`. Saída bruta por projeto em `fase1-fase2-project-{1,2,3}.txt`, incluindo a pergunta `[y/n]` sem resposta e o encerramento sem alterações; `integridade-copias.txt` mostra os hashes SHA-256 iguais antes e depois; `varredura-project-*.txt` é a varredura dos sinais do catálogo (gerada por `varredura_sinais.py`, valores de segredos mascarados). O CLI do Claude Code instalado na máquina (2.0.23) não aceita mais os modelos atuais; a tentativa está registrada em `tentativa-claude-cli.txt`.
- **Fase 3.** Executada antes, com Codex (commits `831f516` e `0063c95`), e ajustada em 2026-12-21 (controllers da loja por domínio, models do LMS por domínio, `utcnow` substituído). Não há transcrição da sessão original do Codex no repositório; os logs [antes.log](reports/antes.log) e [depois.log](reports/depois.log) registram os ensaios HTTP daquela época.

### Mudanças intencionais de comportamento

- `POST /admin/reset-db` e `POST /admin/query` da loja respondem 403.
- Serializadores não devolvem `senha`/`password`; o `/health` da loja não devolve `secret_key`, `db_path` nem `debug`.
- Senhas: a loja e Tarefas usam `werkzeug.security` e migram hashes legados no primeiro login válido. Os usuários semeados da loja recebem senha aleatória em bancos novos; o `seed.py` de Tarefas usa `SEED_PASSWORD` ou uma senha aleatória.
- LMS: a senha informada no checkout (`pwd`) é gravada como `scrypt$<salt>$<hash>`; sem senha, a coluna fica nula (a base atribuía `"123456"`). O cartão é usado só para a decisão do gateway simulado e não é registrado.
- LMS: excluir um usuário preserva matrícula e pagamento com `user_id` nulo, mantendo o relatório financeiro coerente.

### Comportamento da skill em stacks diferentes

- **Monolito Flask (loja):** Fase 1 classificou como monolítico sem camadas; a Fase 2 concentrou CRITICALs em segurança e God File.
- **Express com God Class (LMS):** o mesmo catálogo detectou a classe única, o log do cartão e o estado global; não houve APIs deprecated na base.
- **Flask parcialmente organizado (Tarefas):** a skill reconheceu as pastas existentes, classificou a arquitetura como parcialmente em camadas, preservou os blueprints e apontou o desvio (lógica nas rotas, métodos do model sem uso) em vez de recriar tudo.

### Limitações conhecidas

- As três APIs continuam sem autenticação (contrato original); `/api/admin/financial-report`, `DELETE /api/users/:id` e a troca de `role` em Tarefas seguem abertos. Está registrado como pendência nos relatórios.
- `CORS(app)` permanece aberto nas APIs Flask.
- O LMS usa SQLite em memória, como a base; os dados somem ao reiniciar.

## Como Executar

### Pré-requisitos

- Para rodar a skill: Codex CLI configurado (a skill está em `.agents/skills/`) ou Claude Code, copiando a pasta para `.claude/skills/refactor-arch/`.
- Para validar as APIs: Docker com Compose v2 **ou** Python 3.12+ e Node.js 22 LTS; Python 3 para o cliente de testes. Portas 8431 a 8433 livres.

### Ordem sugerida

1. Obtenha a base sem refatoração em uma pasta de trabalho: `git worktree add ../base-6d1ce62 6d1ce62`.
2. Copie a skill para cada projeto da base: `cp -r code-smells-project/.agents ../base-6d1ce62/code-smells-project/` (repita para os outros dois).
3. Execute a skill no projeto 1 (monolito), revise o relatório e responda `y` ou `n`:
   ```sh
   cd ../base-6d1ce62/code-smells-project
   codex '$refactor-arch'          # ou: claude "/refactor-arch"
   ```
4. Repita nos projetos 2 (`ecommerce-api-legacy`) e 3 (`task-manager-api`).
5. Salve a saída da Fase 2 de cada projeto em `reports/audit-project-{1,2,3}.md`.
6. Valide boot e endpoints com uma das opções abaixo.

### Validar com Docker

```sh
docker compose up -d --build --wait && python3 tests/contracts.py
```

No PowerShell:

```powershell
docker compose up -d --build --wait
if ($LASTEXITCODE -eq 0) { python tests/contracts.py }
```

O Compose aguarda o healthcheck HTTP dos três serviços. A suíte imprime cada chamada (`porta método caminho status`) e termina com `OK shop`, `OK courses` e `OK tasks`. Use bancos descartáveis: a suíte cria e apaga dados. Encerre com `docker compose down`. As variáveis `LOJA_PORT`, `CURSOS_PORT` e `TAREFAS_PORT` mudam as portas do Compose e da suíte.

### Validar sem Docker

Em três terminais, a partir da raiz do repositório:

```sh
# Loja (porta 8431)
cd code-smells-project && python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt && SHOP_DB=/tmp/loja.db PORT=8431 python3 app.py

# LMS (porta 8432)
cd ecommerce-api-legacy && npm ci && PORT=8432 npm start

# Tarefas (porta 8433)
cd task-manager-api && python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt && DATABASE_URL=sqlite:////tmp/tarefas.db PORT=8433 python3 app.py
```

Depois, em um quarto terminal: `python3 tests/contracts.py`.

### Endpoints para conferência manual

- [Loja · health](http://localhost:8431/health)
- [LMS · relatório financeiro](http://localhost:8432/api/admin/financial-report)
- [Tarefas · health](http://localhost:8433/health)

[Enunciado original](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce62/README.md)
