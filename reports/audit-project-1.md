================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python + Flask 3.1.1 + SQLite (sqlite3)
Files:   4 analyzed | ~780 lines of code
Commit:  6d1ce62 (base original, antes da refatoração)

> Execução da Fase 2 refeita em 2026-12-21 por Claude Code (modelo Opus 5.5) seguindo o `SKILL.md` atual sobre uma cópia de `git archive 6d1ce62`. Saída bruta, varredura de sinais e prova de que nenhum arquivo foi alterado: [execucao-2026-12-21/](execucao-2026-12-21/). A versão anterior deste relatório (8 findings, commit `ab2bfe1`) foi produzida com Codex e omitia as credenciais hardcoded; esta versão a substitui.

## Summary
CRITICAL: 6 | HIGH: 5 | MEDIUM: 5 | LOW: 4

## Findings

### [CRITICAL] Credencial ou segredo hardcoded (AP-01)
File: app.py:7, controllers.py:289, database.py:75-79
Description: `SECRET_KEY` literal na configuração do Flask (valor omitido); o mesmo valor é repetido na resposta de `/health`; o seed cria o usuário `admin` e dois clientes com senhas literais fracas (valores omitidos).
Impact: quem lê o repositório pode forjar sessões assinadas e entrar como administrador em qualquer banco criado pelo seed.
Recommendation: ler `SECRET_KEY` do ambiente com default efêmero aleatório; seed com senhas aleatórias já com hash; remover o valor da resposta de health (Playbook T-01, T-04, T-05).

### [CRITICAL] SQL Injection (AP-02)
File: models.py:28, models.py:47-50, models.py:57-61, models.py:68, models.py:92, models.py:109-111, models.py:126-129, models.py:140, models.py:148-151, models.py:155-166, models.py:174, models.py:188, models.py:192, models.py:220, models.py:224, models.py:279-281, models.py:289-297
Description: todas as consultas do módulo de dados concatenam valores da requisição (`"... WHERE email = '" + email + "' AND senha = '" + senha + "'"`, `query += " AND categoria = '" + categoria + "'"`, `LIKE '%" + termo + "%'`).
Impact: bypass de login, leitura e alteração arbitrária do banco a partir de qualquer endpoint com entrada textual (login, cadastro, busca, status de pedido).
Recommendation: placeholders `?` com parâmetros separados e montagem de filtros por lista de cláusulas (Playbook T-02).

### [CRITICAL] God Class / God File (AP-03)
File: models.py:1-314, app.py:1-88
Description: `models.py` concentra SQL, validação de estoque, cálculo de desconto e formatação JSON de 4 domínios (produtos, usuários, pedidos, relatórios). `app.py` mistura configuração, registro de rotas e SQL administrativo (`app.py:47-78`).
Impact: impossível testar uma regra isoladamente; qualquer mudança em um domínio exige editar o arquivo de todos.
Recommendation: separar `models/<domínio>`, `controllers/<domínio>`, `views/routes.py` e um entry point que só monta a aplicação (Playbook T-03).

### [CRITICAL] Dado sensível exposto em resposta ou log (AP-04)
File: models.py:83, models.py:99, controllers.py:285-289, controllers.py:179, controllers.py:182
Description: `GET /usuarios` e `GET /usuarios/<id>` devolvem o campo `senha`; `/health` devolve `db_path`, `debug` e `secret_key`; login bem-sucedido e falho registram o e-mail com `print`.
Impact: vazamento de credenciais e da chave de assinatura para qualquer cliente HTTP sem autenticação.
Recommendation: serializador com lista explícita de campos públicos; health só com status e contadores; log sem PII (Playbook T-05).

### [CRITICAL] Senha em texto plano (AP-05)
File: models.py:126-129, models.py:109-111, database.py:31, database.py:80-83
Description: senhas são gravadas como recebidas e comparadas diretamente no SQL do login.
Impact: qualquer leitura do banco (inclusive pela injeção de AP-02 ou por `/admin/query`) expõe as senhas de todos os usuários.
Recommendation: `generate_password_hash`/`check_password_hash` com migração no primeiro login dos registros legados (Playbook T-04).

### [CRITICAL] Endpoint destrutivo ou de execução arbitrária sem autorização (AP-06)
File: app.py:47-57, app.py:59-78
Description: `POST /admin/reset-db` apaga todas as tabelas e `POST /admin/query` executa o SQL recebido no corpo, ambos sem autenticação.
Impact: qualquer cliente pode apagar ou ler o banco inteiro.
Recommendation: remover a execução por HTTP ou responder 403 explícito; manutenção só por script local (Playbook T-15).

### [HIGH] Regra de negócio no controller (AP-07)
File: controllers.py:43-54, controllers.py:242-250, controllers.py:208-210
Description: limites de nome, lista de categorias válidas, transições de status e disparo de notificações ficam nos handlers HTTP.
Impact: regras não reutilizáveis nem testáveis sem um request Flask; a atualização de produto não aplica as mesmas regras da criação.
Recommendation: mover constantes e regras para o model do domínio; controller só valida a forma da entrada e escolhe o status HTTP (Playbook T-06).

### [HIGH] Acoplamento forte sem injeção de dependência (AP-08)
File: controllers.py:2-3, controllers.py:264-274, app.py:4, app.py:49-55
Description: controllers e entry point importam `get_db` concreto e executam SQL diretamente, além de chamar o módulo `models` global.
Impact: não há como substituir a persistência em teste; controllers conhecem o esquema do banco.
Recommendation: controllers dependem apenas dos models; contadores do health vão para o model de catálogo (Playbook T-07).

### [HIGH] Estado global mutável (AP-09)
File: database.py:4-11
Description: `global db_connection` com uma única conexão `check_same_thread=False` compartilhada por todas as requisições e threads.
Impact: transações de requisições concorrentes se misturam; um `commit` de uma requisição confirma escritas parciais de outra.
Recommendation: conexão por requisição em `flask.g` com `teardown_appcontext` (Playbook T-08).

### [HIGH] Escritas dependentes fora de transação (AP-10)
File: models.py:137-169
Description: o pedido verifica o estoque item a item, grava cabeçalho, itens e baixa de estoque sem transação explícita e sem condição atômica de estoque; a verificação ignora o mesmo produto repetido no pedido.
Impact: estoque negativo e pedidos parcialmente gravados sob concorrência ou falha intermediária.
Recommendation: `BEGIN IMMEDIATE`/`with db:` envolvendo validação e escrita, somando quantidades por produto (Playbook T-09).

### [HIGH] Modo debug ligado no código (AP-11)
File: app.py:8, app.py:88, controllers.py:288
Description: `DEBUG = True` na configuração e `app.run(host="0.0.0.0", debug=True)`.
Impact: o debugger interativo do Werkzeug fica acessível na rede e permite execução de código; stack traces vazam código.
Recommendation: debug só por variável de ambiente, desligado por padrão (Playbook T-01, T-15).

### [MEDIUM] Query N+1 (AP-12)
File: models.py:177-200, models.py:209-232
Description: para cada pedido, uma consulta busca os itens (`cursor2`) e, para cada item, outra busca o nome do produto (`cursor3`).
Impact: 1 + P + I consultas por listagem; latência cresce linearmente com o histórico.
Recommendation: um `SELECT` com `LEFT JOIN` em itens e produtos, agrupando em memória (Playbook T-10).

### [MEDIUM] Validação de entrada ausente ou inconsistente (AP-13)
File: controllers.py:167-171, controllers.py:237-240, controllers.py:195-201, controllers.py:64-90
Description: login e atualização de status chamam `.get` em corpo possivelmente nulo; itens do pedido não têm tipo/quantidade validados; a atualização de produto não valida tamanho do nome nem categoria, ao contrário da criação.
Impact: corpo inválido vira 500 em vez de 400; dados inconsistentes entram por PUT.
Recommendation: validador único por entidade com modo parcial e erros 400 (Playbook T-12).

### [MEDIUM] Erro suprimido e tratamento não centralizado (AP-14)
File: controllers.py:10-12, controllers.py:21-22, controllers.py:60-62, controllers.py:95-96, controllers.py:108-109, controllers.py:125-126, controllers.py:133-134, controllers.py:143-144, controllers.py:164-165, controllers.py:185-186, controllers.py:218-220, controllers.py:226-227, controllers.py:234-235, controllers.py:254-255, controllers.py:261-262, controllers.py:291-292, app.py:77-78
Description: cada handler repete `except Exception as e: return jsonify({"erro": str(e)}), 500`.
Impact: mensagens internas (SQL, caminhos) chegam ao cliente; não há ponto único de log nem de tradução de erros.
Recommendation: `@app.errorhandler(Exception)` central com mensagem genérica para 500 (Playbook T-11).

### [MEDIUM] Duplicação de regra ou serialização (AP-15)
File: models.py:12-21, models.py:31-40, models.py:304-313, models.py:171-201, models.py:203-233, controllers.py:28-46, controllers.py:72-90
Description: a serialização de produto aparece 3 vezes; as listagens de pedidos por usuário e geral são cópias; as validações de criação e atualização de produto são repetidas.
Impact: correções precisam ser replicadas; versões divergem (ex.: PUT sem validação de categoria).
Recommendation: uma função de leitura por entidade e um validador compartilhado (Playbook T-06, T-12).

### [MEDIUM] Efeito colateral acoplado ao fluxo HTTP (AP-17)
File: controllers.py:208-210, controllers.py:247-250
Description: envio de e-mail, SMS, push e notificações de status simulados com `print` dentro do handler.
Impact: integração real bloquearia a resposta e não pode ser substituída em teste.
Recommendation: serviço de notificação injetado no composition root (Playbook T-07).

### [LOW] Magic numbers e literais de domínio (AP-18)
File: models.py:256-262, controllers.py:47-52, controllers.py:242
Description: faixas de desconto `10000/5000/1000` e taxas `0.1/0.05/0.02`, limites `2` e `200` do nome, listas literais de categorias e status.
Impact: regra de negócio escondida em literais; alterar uma faixa exige caçar todos os usos.
Recommendation: constantes nomeadas no model do domínio (Playbook T-14).

### [LOW] Nomes opacos (AP-19)
File: models.py:187, models.py:191, models.py:219, models.py:223, controllers.py:14, controllers.py:56, controllers.py:160, models.py:24
Description: `cursor2`/`cursor3` descrevem ordem de criação, não papel; parâmetros e variáveis chamados `id` sombreiam o built-in.
Impact: leitura mais lenta e risco de confusão entre IDs de entidades diferentes.
Recommendation: nomes por papel (`itens_cursor`, `produto_id`, `usuario_id`) (Playbook T-14).

### [LOW] `print` como log (AP-20)
File: controllers.py:8, controllers.py:11, controllers.py:57, controllers.py:61, controllers.py:106, controllers.py:161, controllers.py:179, controllers.py:182, controllers.py:219, app.py:56, app.py:83-86
Description: mensagens de diagnóstico e banner de inicialização com `print` e concatenação.
Impact: sem nível, sem destino configurável; mistura PII com saída padrão.
Recommendation: `logging` com parâmetros e sem dados pessoais (Playbook T-14).

### [LOW] Imports mortos (AP-21)
File: models.py:2, database.py:2
Description: `import sqlite3` em `models.py` e `import os` em `database.py` não são usados.
Impact: ruído e dependências aparentes que não existem.
Recommendation: remover (Playbook T-14).

================================
Total: 20 findings
================================

## Limites do diagnóstico
- Leitura estática dos 4 arquivos-fonte da base; nenhum endpoint foi chamado nesta execução e nenhum payload de injeção foi testado.
- Nenhuma API deprecated encontrada (AP-16): o código usa só `sqlite3` e APIs estáveis do Flask 3.1.
- Concorrência (AP-09/AP-10) é inferida do código; não houve teste de carga.

## Plano proposto para a Fase 3
T-01 (config) → T-15 (admin) → T-02 (SQL) → T-04/T-05 (senha e serialização) → T-08/T-09 (conexão por requisição, transação do pedido) → T-03/T-06/T-07 (models, controllers e routes por domínio) → T-10 (JOIN) → T-11/T-12 (error handler e validação) → T-14 (constantes, nomes, logging).

---

## Fase 3 · Rastreabilidade (código já refatorado neste repositório)

A Fase 3 foi executada anteriormente (commits `831f516` e `0063c95`) e ajustada em 2026-12-21; ela **não** foi reexecutada sobre a base nesta sessão. Situação de cada finding no código atual de `code-smells-project/`:

| Finding | Onde foi tratado | Evidência observável |
|---|---|---|
| AP-01 | `config.py` (`SECRET_KEY` do ambiente), `database.py` (seed com senhas aleatórias já com hash), `controllers/sistema.py` | `tests/contracts.py` falha se qualquer JSON contiver `secret_key`, `senha` ou `password` |
| AP-02 | `models/catalogo.py`, `models/usuarios.py`, `models/pedidos.py` com placeholders | busca `?q=Caderno`, login válido/401 |
| AP-03 | `models/`, `controllers/{produtos,usuarios,pedidos,sistema}.py`, `views/routes.py`, `app.py` | inventário de 19 rotas idêntico |
| AP-04 | `models/usuarios.py` (`PUBLIC` sem senha), `controllers/sistema.py` | asserção de campos sensíveis na suíte |
| AP-05 | `models/usuarios.py` (`generate_password_hash` + migração no login) | cadastro seguido de login 200 |
| AP-06 | `views/routes.py` (`/admin/*` → 403) | `POST /admin/reset-db` e `/admin/query` → 403 |
| AP-07 | `models/catalogo.py` (`NOME_MIN`, `NOME_MAX`, `CATEGORIAS_VALIDAS`), `models/pedidos.py` (`STATUS_VALIDOS`, `calcular_desconto`) | criação/status de pedido |
| AP-08 | `controllers/*` dependem só de `models` | `controllers/sistema.py` usa `catalogo.contadores()` |
| AP-09 | `database.py` (`flask.g` + `close_db`) | 53 chamadas em série sem conexão global |
| AP-10 | `models/pedidos.py` (`BEGIN IMMEDIATE`, estoque acumulado por produto) | pedido com item duplicado além do estoque → 400 e estoque inalterado |
| AP-11 | `app.py` sem `debug=True` | boot no contêiner |
| AP-12 | `models/pedidos.py` (`get_todos_pedidos` com JOIN) | `produto_nome` no `GET /pedidos` |
| AP-13 | `controllers/produtos.py` (`_produto_validado` em POST e PUT), `models/pedidos.py` (quantidade) | PUT de produto 200 |
| AP-14 | `app.py` (`@app.errorhandler(Exception)`) | handlers sem `try/except` |
| AP-15 | `models/catalogo.py` (`buscar_produtos` reutilizada), `models/pedidos.py` (uma listagem com filtro opcional) | `GET /pedidos` e `/pedidos/usuario/<id>` |
| AP-17 | prints de notificação removidos | nenhum `print` no código |
| AP-18 | constantes em `models/catalogo.py` e `models/pedidos.py` | relatório de vendas |
| AP-19 | `produto_id`/`usuario_id` em controllers, models e rotas | rotas com os mesmos caminhos |
| AP-20 | `logging` via `app.logger` no handler de erro | — |
| AP-21 | imports removidos | `ruff check --select F` sem achados no projeto |

Remanescente consciente: `CORS(app)` continua aberto para todas as origens porque a API não tem autenticação por cookie; registrar como melhoria futura.

[Execução original (48 requisições)](antes.log) · [Execução refatorada (53 requisições)](depois.log)
