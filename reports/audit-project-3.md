================================
ARCHITECTURE AUDIT REPORT
================================
Project: task-manager-api
Stack:   Python + Flask 3.0.0 + Flask-SQLAlchemy 3.1.1 (SQLAlchemy 2.x) + SQLite
Files:   15 analyzed | ~1158 lines of code
Commit:  6d1ce62 (base original, antes da refatoração)

> Execução da Fase 2 refeita em 2026-12-21 por Claude Code (modelo Opus 5.5) seguindo o `SKILL.md` atual sobre uma cópia de `git archive 6d1ce62`. Saída bruta, varredura de sinais e prova de que nenhum arquivo foi alterado: [execucao-2026-12-21/](execucao-2026-12-21/). A versão anterior deste relatório (7 findings, commit `ab2bfe1`) foi produzida com Codex e omitia a senha SMTP e o hash MD5; esta versão a substitui.

## Summary
CRITICAL: 4 | HIGH: 4 | MEDIUM: 5 | LOW: 4

## Findings

### [CRITICAL] Credencial ou segredo hardcoded (AP-01)
File: app.py:13, services/notification_service.py:7-10, seed.py:19, seed.py:26, seed.py:33
Description: `SECRET_KEY` literal (valor omitido); usuário e senha SMTP literais no construtor do serviço de notificação (valores omitidos); seed cria um administrador com senha literal de 4 caracteres.
Impact: chave de assinatura e credencial de e-mail expostas no repositório; banco semeado tem admin com senha conhecida.
Recommendation: `config.py` lendo o ambiente; credenciais SMTP injetadas no serviço; seed com senhas vindas do ambiente ou aleatórias (Playbook T-01, T-07).

### [CRITICAL] God File em rotas (AP-03)
File: routes/task_routes.py:1-299, routes/report_routes.py:1-223
Description: os blueprints contêm consultas ORM, validação, cálculo de atraso, estatísticas e serialização manual; `report_routes.py` mistura relatórios e o CRUD completo de categorias. As pastas `models/`, `services/` e `utils/` existem mas são contornadas.
Impact: as camadas existentes não protegem nada: toda regra vive no arquivo de rota e não é testável sem HTTP. Classificado CRITICAL porque cada arquivo reúne banco, regra e roteamento (catálogo AP-03).
Recommendation: preservar os blueprints como camada de rotas e mover a lógica para `controllers/` e `services/`; separar categorias de relatórios (Playbook T-03, T-06).

### [CRITICAL] Dado sensível exposto em resposta (AP-04)
File: models/user.py:16-25, routes/user_routes.py:33, routes/user_routes.py:85, routes/user_routes.py:129, routes/user_routes.py:209
Description: `User.to_dict()` inclui `password`; o serializador é usado em `GET /users/<id>`, `POST /users`, `PUT /users/<id>` e no corpo do login.
Impact: o hash de senha de qualquer usuário é devolvido a qualquer cliente.
Recommendation: lista explícita de campos públicos no serializador (Playbook T-05).

### [CRITICAL] Hash de senha fraco e token previsível (AP-05)
File: models/user.py:27-32, routes/user_routes.py:210
Description: senha com `hashlib.md5` sem salt; o login devolve `'fake-jwt-token-' + id`, previsível e sem assinatura.
Impact: hashes MD5 são quebrados por tabela/força bruta (agravado por AP-04); qualquer pessoa forja o "token" de outro usuário.
Recommendation: `generate_password_hash`/`check_password_hash` com migração no primeiro login; token assinado (ou remover o campo e documentar) (Playbook T-04).

### [HIGH] Operação privilegiada sem autorização (AP-06, calibrado para HIGH)
File: routes/user_routes.py:52, routes/user_routes.py:71-72, routes/user_routes.py:119-122, routes/user_routes.py:134-151
Description: qualquer cliente cria usuário com `role: admin`, promove usuários via `PUT` e exclui usuários; não há autenticação em nenhuma rota.
Impact: escalonamento de privilégio trivial. Calibrado para HIGH porque não há execução arbitrária nem destruição em massa como em AP-06 típico.
Recommendation: papel atribuído só por administrador autenticado; enquanto não houver autenticação, documentar o risco (Playbook T-15).

### [HIGH] Regra de negócio nas rotas (AP-07)
File: routes/task_routes.py:30-39, routes/task_routes.py:71-80, routes/task_routes.py:273-299, routes/user_routes.py:171-180, routes/report_routes.py:12-101, routes/report_routes.py:119-135
Description: cálculo de atraso, taxa de conclusão, estatísticas por status/prioridade e produtividade por usuário são calculados nos handlers, enquanto `Task.is_overdue()` (models/task.py:50-60) existe e não é usado.
Impact: regra divergente entre endpoints e impossível de testar fora do Flask.
Recommendation: usar o método do model e mover agregações para `services/` (Playbook T-06).

### [HIGH] Acoplamento forte sem injeção de dependência (AP-08)
File: services/notification_service.py:4-25
Description: o serviço guarda host, usuário e senha SMTP e instancia `smtplib.SMTP` dentro de `send_email`.
Impact: não há como testar ou trocar o transporte; credenciais ficam acopladas à classe.
Recommendation: injetar fábrica de SMTP e credenciais pelo composition root (Playbook T-07).

### [HIGH] Modo debug e configuração insegura (AP-11)
File: app.py:34, app.py:15
Description: `app.run(debug=True, host='0.0.0.0')` e `CORS(app)` liberado para qualquer origem.
Impact: debugger do Werkzeug exposto na rede permite execução de código.
Recommendation: debug só por variável de ambiente; CORS restrito por configuração (Playbook T-01, T-15).

### [MEDIUM] Query N+1 (AP-12)
File: routes/task_routes.py:41-57, routes/user_routes.py:22, routes/report_routes.py:53-68, routes/report_routes.py:159-164
Description: `User.query.get`/`Category.query.get` por tarefa; `len(u.tasks)` lazy por usuário; uma consulta de tarefas por usuário no relatório; uma contagem por categoria.
Impact: número de consultas cresce com tarefas, usuários e categorias.
Recommendation: `joinedload`/`selectinload` e `GROUP BY` (Playbook T-10).

### [MEDIUM] Validação de entrada ausente ou inconsistente (AP-13)
File: routes/task_routes.py:113, routes/task_routes.py:166-171, routes/task_routes.py:182, routes/report_routes.py:196-202, routes/user_routes.py:102-103, routes/user_routes.py:124-125
Description: prioridade comparada sem conversão (string → `TypeError` 500); título do PUT sem checagem de tipo; `update_category` usa `data` sem checar nulo e não valida cor (`is_valid_color` existe em utils); nome e `active` do usuário aceitos sem validação.
Impact: corpo malformado vira 500; dados inválidos persistidos.
Recommendation: validador único com modo parcial (Playbook T-12).

### [MEDIUM] Erro suprimido por captura ampla (AP-14)
File: routes/task_routes.py:62-63, routes/task_routes.py:137-138, routes/task_routes.py:204-205, routes/task_routes.py:236-238, routes/user_routes.py:130-132, routes/user_routes.py:149-151, routes/report_routes.py:186-188, routes/report_routes.py:207-209, routes/report_routes.py:221-223, utils/helpers.py:44-50, utils/helpers.py:88-89
Description: `except:` sem tipo em handlers e utilitários; não há `errorhandler` central.
Impact: falhas de banco e bugs viram respostas genéricas sem log; `KeyboardInterrupt`/`SystemExit` também são capturados.
Recommendation: capturar só o erro esperado (`ValueError`) e registrar um error handler central com rollback (Playbook T-11).

### [MEDIUM] Duplicação de regra e serialização (AP-15)
File: routes/task_routes.py:17-28, routes/task_routes.py:96-114, routes/task_routes.py:166-184, routes/user_routes.py:61, routes/user_routes.py:106, utils/helpers.py:57-108, models/task.py:38-48
Description: serialização manual que replica `Task.to_dict()`; validações de título/status/prioridade copiadas entre POST e PUT e de novo em `process_task_data` (não usado) e em `Task.validate_*` (não usados); regex de e-mail repetida em vez de `validate_email`.
Impact: correções precisam ser aplicadas em vários lugares; já há divergência entre eles.
Recommendation: uma fonte para cada regra, usada por criação e atualização (Playbook T-06, T-12).

### [MEDIUM] APIs deprecated (AP-16)
File: routes/task_routes.py:42, routes/task_routes.py:51, routes/task_routes.py:67, routes/task_routes.py:117, routes/task_routes.py:122, routes/task_routes.py:158, routes/task_routes.py:188, routes/task_routes.py:195, routes/task_routes.py:227, routes/user_routes.py:29, routes/user_routes.py:94, routes/user_routes.py:136, routes/user_routes.py:155, routes/report_routes.py:105, routes/report_routes.py:192, routes/report_routes.py:213, models/task.py:15-16, models/task.py:52, models/user.py:14, models/category.py:11, routes/task_routes.py:31, routes/task_routes.py:72, routes/task_routes.py:215, routes/task_routes.py:285, routes/user_routes.py:172, routes/report_routes.py:35, routes/report_routes.py:42, routes/report_routes.py:45, routes/report_routes.py:71, routes/report_routes.py:133, services/notification_service.py:35, utils/helpers.py:38, seed.py:66-74
Description: `Model.query.get(id)` é API legada no SQLAlchemy 2.x (exigido pelo Flask-SQLAlchemy 3.1.1); `datetime.utcnow()` é deprecated desde o Python 3.12.
Impact: avisos de depreciação hoje e quebra em versões futuras.
Recommendation: `db.session.get(Model, id)` e `datetime.now(timezone.utc)` (sem `tzinfo` se as colunas forem naive) (Playbook T-13).

### [LOW] Magic numbers e constantes ignoradas (AP-18)
File: routes/task_routes.py:96, routes/task_routes.py:99, routes/task_routes.py:113, routes/task_routes.py:167, routes/task_routes.py:169, routes/task_routes.py:182, routes/user_routes.py:64, routes/user_routes.py:115, routes/report_routes.py:129, models/task.py:46, utils/helpers.py:64, utils/helpers.py:84
Description: limites `3`, `200`, `1..5`, `4` e `<= 2` literais, embora `utils/helpers.py:110-116` defina `MIN_TITLE_LENGTH`, `MAX_TITLE_LENGTH`, `MIN_PASSWORD_LENGTH` e afins.
Impact: limites divergentes ao mudar uma regra.
Recommendation: usar as constantes existentes (Playbook T-14).

### [LOW] Nomes opacos e predicados verbosos (AP-19)
File: routes/report_routes.py:24-28, models/user.py:34-38, models/task.py:38-48
Description: `p1`..`p5` para contagens por prioridade; `if cond: return True else: return False` em vez de retornar a comparação.
Impact: leitura mais lenta do relatório e dos models.
Recommendation: dicionário por prioridade nomeada; retornar a expressão booleana (Playbook T-14).

### [LOW] `print` como log (AP-20)
File: routes/task_routes.py:149, routes/task_routes.py:153, routes/task_routes.py:219, routes/task_routes.py:234, routes/user_routes.py:83, routes/user_routes.py:89, routes/user_routes.py:147, services/notification_service.py:21, services/notification_service.py:24, utils/helpers.py:39, utils/helpers.py:41
Description: mensagens de diagnóstico com `print`, incluindo nome do usuário.
Impact: sem nível nem destino configurável; PII na saída padrão.
Recommendation: `logging` com parâmetros (Playbook T-14).

### [LOW] Imports e código mortos (AP-21)
File: app.py:7, routes/task_routes.py:7, routes/user_routes.py:6, routes/report_routes.py:7-8, models/task.py:3, utils/helpers.py:3-7, services/notification_service.py:4-48, utils/helpers.py:57-108
Description: `os`, `sys`, `json`, `time`, `hashlib`, `math`, `format_date` e `calculate_percentage` importados sem uso; `NotificationService` nunca é instanciado; `process_task_data` nunca é chamada.
Impact: ruído e falsa impressão de que notificação e validação centralizada estão ativas.
Recommendation: remover ou integrar explicitamente (Playbook T-14).

================================
Total: 17 findings
================================

## Limites do diagnóstico
- Leitura estática dos 15 arquivos-fonte da base (inclui 3 `__init__.py` triviais e `seed.py`); nenhum endpoint foi chamado nesta execução.
- A versão do Python não é declarada no projeto base; AP-16 para `utcnow` vale para Python ≥ 3.12 (a imagem usada na Fase 3 é `python:3.12-slim`).
- O serviço de notificação não é chamado por nenhuma rota; o risco de AP-01/AP-08 nele é latente.

## Plano proposto para a Fase 3
T-01 (config) → T-05/T-04 (serializador e hash) → T-03/T-06 (controllers por domínio, blueprints preservados, `services/reports.py`) → T-10 (eager loading) → T-11/T-12 (error handler e validação) → T-13 (`session.get`, `utc_now`) → T-14 (constantes, nomes, logging, imports).

---

## Fase 3 · Rastreabilidade (código já refatorado neste repositório)

A Fase 3 foi executada anteriormente (commits `831f516` e `0063c95`) e ajustada em 2026-12-21; ela **não** foi reexecutada sobre a base nesta sessão. Situação no código atual de `task-manager-api/`:

| Finding | Onde foi tratado | Evidência observável |
|---|---|---|
| AP-01 | `config.py` (`SECRET_KEY` do ambiente); `services/notification_service.py` lê `SMTP_USER`/`SMTP_PASSWORD`; `seed.py` usa `SEED_PASSWORD` ou senha aleatória (2026-12-21) | seed executado com banco descartável |
| AP-03 | `routes/*` só registram; lógica em `controllers/{task,user,report}.py` e `services/reports.py` | 23 chamadas da suíte |
| AP-04 | `models/user.py` sem `password` em `to_dict()` | asserção de campos sensíveis na suíte |
| AP-05 | `models/user.py` (`generate_password_hash`, MD5 legado aceito e regravado no primeiro login); `controllers/user.py` emite token assinado com `URLSafeTimedSerializer` | cadastro + login 200 |
| AP-06 | **Pendente**: API sem autenticação; registrado como limitação | — |
| AP-07 | `Task.is_overdue()` reutilizado; agregações em `services/reports.py` | `overdue` muda após `status: done` |
| AP-11 | `app.py` sem `debug=True` | boot no contêiner |
| AP-12 | `joinedload`/`selectinload` em `controllers/task.py` e `services/reports.py` | `user_name` na listagem |
| AP-08 | **Parcial**: credenciais SMTP saem do ambiente, mas o serviço ainda instancia `smtplib.SMTP` internamente; não é chamado por nenhuma rota | — |
| AP-14 | `@app.errorhandler(Exception)` com rollback em `app.py`; `except (TypeError, ValueError)` em `utils/helpers.py` e nos controllers | — |
| AP-16 | `db.session.get` nos controllers; `utils.helpers.utc_now()` no lugar de `datetime.utcnow()` (2026-12-21) | `python -W error::DeprecationWarning` com cadastro, tarefa, stats e resumo sem erro |
| AP-18 | `MIN_TITLE_LENGTH`, `MAX_TITLE_LENGTH`, `VALID_STATUSES` usados nos controllers | — |
| AP-19 | `is_admin()` retorna a comparação | — |
| AP-21 | imports mortos removidos de `utils/helpers.py`, `services/reports.py`, `seed.py` | `ruff check --select F` sem achados além do registro de models em `models/__init__.py` |

AP-13, AP-15 e AP-20 não foram rastreados item a item nesta revisão: os controllers concentram as validações e não usam `print`, mas `seed.py` (script de linha de comando) ainda imprime o resumo do seed. CORS segue aberto, como na loja.

[Execução original (48 requisições)](antes.log) · [Execução refatorada (53 requisições)](depois.log)
