# Fase 2 · Catálogo de anti-patterns

Escala de severidade (MVC/SOLID):

- **CRITICAL**: expõe dados sensíveis, permite ataque direto ou anula a separação de responsabilidades (credencial hardcoded, SQL Injection, God Class).
- **HIGH**: violação forte de MVC/SOLID que dificulta muito manutenção e teste (regra de negócio no controller, acoplamento sem injeção de dependência, estado global mutável).
- **MEDIUM**: padronização, duplicação, performance moderada (N+1, middleware inadequado, validação ausente).
- **LOW**: legibilidade, nomes ruins, magic numbers.

Aplique **todos** os padrões abaixo em **todos** os arquivos do inventário. Os sinais são buscas concretas: se o sinal aparece e a leitura do trecho confirma o problema, há finding. A coluna "Playbook" indica a transformação em `playbook.md`.

## Resumo

| ID | Anti-pattern | Severidade | Playbook |
|---|---|---|---|
| AP-01 | Credencial ou segredo hardcoded | CRITICAL | T-01 |
| AP-02 | SQL Injection (SQL montado com entrada) | CRITICAL | T-02 |
| AP-03 | God Class / God File | CRITICAL | T-03 |
| AP-04 | Dado sensível exposto em resposta ou log | CRITICAL | T-05 |
| AP-05 | Senha em texto plano ou hash fraco | CRITICAL | T-04 |
| AP-06 | Endpoint destrutivo ou de execução arbitrária sem autorização | CRITICAL | T-15 |
| AP-07 | Regra de negócio no controller/rota | HIGH | T-06 |
| AP-08 | Acoplamento forte sem injeção de dependência | HIGH | T-07 |
| AP-09 | Estado global mutável | HIGH | T-08 |
| AP-10 | Escritas dependentes fora de transação | HIGH | T-09 |
| AP-11 | Modo debug/configuração insegura ligada no código | HIGH | T-01, T-15 |
| AP-12 | Query N+1 | MEDIUM | T-10 |
| AP-13 | Validação de entrada ausente ou inconsistente | MEDIUM | T-12 |
| AP-14 | Erro suprimido / captura ampla / tratamento não centralizado | MEDIUM | T-11 |
| AP-15 | Duplicação de regra ou de serialização | MEDIUM | T-06, T-12 |
| AP-16 | API deprecated | MEDIUM | T-13 |
| AP-17 | Efeito colateral acoplado ao fluxo HTTP (notificação, e-mail, cache) | MEDIUM | T-07 |
| AP-18 | Magic numbers e literais de domínio | LOW | T-14 |
| AP-19 | Nomes opacos | LOW | T-14 |
| AP-20 | `print`/`console.log` como log | LOW | T-14 |
| AP-21 | Imports e código mortos | LOW | T-14 |

## CRITICAL

### AP-01 · Credencial ou segredo hardcoded
- **Sinais**: atribuição de literal string a nomes que contenham `secret`, `key`, `token`, `password`, `passwd`, `pass`, `pwd`, `senha`, `api_key`, `credential`, `dsn`; prefixos conhecidos (`pk_live_`, `sk_live_`, `sk-`, `AKIA`, `ghp_`, `xox`); `config["SECRET_KEY"] = "..."`; objetos/dicts `config = { ...Pass: "...", ...Key: "..." }`; senha de SMTP/banco em atributo de classe; URI com usuário e senha (`postgres://user:pass@`); seed com senhas reais de usuários administrativos.
- **Não é finding**: leitura de variável de ambiente (`os.getenv`, `process.env`) sem default secreto; valores de exemplo em `.env.example`.
- **Impacto**: qualquer pessoa com acesso ao repositório obtém a credencial; rotação exige deploy.
- Reporte **cada arquivo** com segredo; agrupe vários segredos do mesmo objeto em um finding.

### AP-02 · SQL Injection
- **Sinais**: `execute(`/`run(`/`get(`/`all(`/`query(` recebendo string construída com `+`, f-string, `%`, `.format(` ou template literal contendo variável; `"... WHERE x = '" + valor + "'"`; montagem incremental `query += " AND campo = '" + filtro + "'"`; `LIKE '%" + termo + "%'`.
- **Não é finding**: placeholders (`?`, `%s`, `:nome`, `$1`) com parâmetros separados; ORM com filtros (`filter_by`, `.where(Model.col == x)`).
- Liste todas as linhas afetadas no mesmo finding se a causa for a mesma camada.

### AP-03 · God Class / God File
- **Sinais** (3 ou mais no mesmo arquivo/classe): abre conexão ou cria schema; registra rotas; contém SQL ou chamadas ORM; contém validação de entrada; contém regra de negócio (cálculo, status, desconto); formata resposta; cobre 2+ domínios (ex.: produtos + usuários + pedidos); arquivo > 200 linhas com funções de domínios distintos; classe `*Manager`/`*Helper`/`App` com métodos `initDb` + `setupRoutes`.
- **Severidade**: sempre CRITICAL quando há banco + regras + roteamento no mesmo arquivo/classe. Se o arquivo concentrar só regras e dados de vários domínios, sem roteamento, classifique HIGH e justifique.

### AP-04 · Dado sensível exposto em resposta ou log
- **Sinais**: serializador (`to_dict`, `toJSON`, dict literal de resposta) que inclui `password`, `senha`, `pass`, `hash`, `token`, `secret`; endpoint de health/status que devolve configuração (`secret_key`, `db_path`, `debug`); `print`/`console.log`/`logger` com número de cartão, senha, token ou chave; mensagens de erro com `str(e)` devolvidas ao cliente (vazam SQL e caminhos).
- **Impacto**: vazamento de credenciais/PII e de detalhes internos.

### AP-05 · Senha em texto plano ou hash fraco
- **Sinais**: `INSERT` de senha recebida sem transformação; comparação `senha = '<entrada>'` no SQL; `hashlib.md5(`, `hashlib.sha1(`, `sha256` sem salt e sem custo para senha; `createHash('md5'|'sha1')`; Base64 tratado como hash; laços caseiros "criptografando" senha; senha padrão quando ausente (`pwd || "123456"`).
- **Substituto**: algoritmos com salt e custo (`werkzeug.security.generate_password_hash`, `bcrypt`, `argon2`, `crypto.scrypt`).

### AP-06 · Endpoint destrutivo ou de execução arbitrária sem autorização
- **Sinais**: rota que executa SQL/código recebido no corpo (`execute(dados["sql"])`, `eval`); rota que apaga/reseta o banco (`DELETE FROM` em todas as tabelas, `drop_all`) sem verificação de identidade/papel; rotas `/admin/*` sem middleware/decorator de autenticação.

## HIGH

### AP-07 · Regra de negócio no controller/rota
- **Sinais**: handler HTTP com cálculo de domínio (totais, descontos, status derivado como "atrasado"), laços que agregam dados, múltiplas consultas encadeadas, decisões de fluxo de pagamento; handler com mais de ~40 linhas; mesmo cálculo copiado entre handlers.
- Em projeto parcialmente organizado, também vale quando `routes/` contém consultas ORM e regras, enquanto `models/`/`services/` ficam subutilizados.

### AP-08 · Acoplamento forte sem injeção de dependência
- **Sinais**: classe/módulo que instancia a própria conexão (`new Database(`, `sqlite3.connect(`) ou serviço externo (`smtplib.SMTP(`) dentro do construtor/handler; `import` de objeto concreto global usado direto nas regras; impossibilidade de substituir a dependência em teste sem monkeypatch.

### AP-09 · Estado global mutável
- **Sinais**: `global x` seguido de atribuição; variável de módulo reatribuída em runtime (`db_connection = None` e depois setada); conexão única compartilhada entre requisições com `check_same_thread=False`; caches/contadores em objeto de módulo (`let cache = {}`, `let total = 0`) alterados por handlers; listas acumulando dados em instância singleton.

### AP-10 · Escritas dependentes fora de transação
- **Sinais**: sequência de `INSERT`/`UPDATE` que forma um caso de uso (pedido + itens + estoque; matrícula + pagamento + auditoria) com `commit` intermediário ou callbacks independentes sem `BEGIN/COMMIT/ROLLBACK`; `return` de erro no meio do laço depois de já ter escrito; verificação de estoque/saldo separada da escrita.

### AP-11 · Modo debug ou configuração insegura no código
- **Sinais**: `DEBUG = True`, `app.config["DEBUG"] = True`, `app.run(debug=True)`, `NODE_ENV` forçado a `development`, `CORS(app)` liberado para todas as origens em API com credenciais, `host="0.0.0.0"` combinado com debug.
- **Impacto**: o debugger interativo do Werkzeug permite execução de código remoto se exposto; stack traces vazam código. Eleve a CRITICAL se o debugger estiver acessível externamente.

## MEDIUM

### AP-12 · Query N+1
- **Sinais**: consulta dentro de `for`/`forEach`/`map` sobre resultado de outra consulta (`for row in rows: cursor.execute(...)`, `Model.query.get(x.fk)` no laço, `db.get(` dentro de `forEach`); acesso a relacionamento lazy dentro de laço (`len(u.tasks)`); contagem por item (`.count()` por categoria/usuário).
- **Substituto**: JOIN, `IN (...)`, `joinedload`/`selectinload`, `GROUP BY`.

### AP-13 · Validação de entrada ausente ou inconsistente
- **Sinais**: `request.get_json()`/`req.body` usado sem checar tipo/nulo (`dados.get` em `None`); campo numérico comparado sem conversão (`priority < 1` com string); endpoint de criação valida campos que o de atualização não valida; e-mail/estado/enum sem verificação; ID de rota sem validação de existência antes de escrever.

### AP-14 · Erro suprimido, captura ampla ou tratamento não centralizado
- **Sinais**: `except:` ou `except Exception` que devolve `None`/lista vazia/sucesso; callback que ignora `err` e responde sucesso; `try/except` repetido em todo handler devolvendo `str(e)`; ausência de `@app.errorhandler`/middleware de erro `(err, req, res, next)`.

### AP-15 · Duplicação de regra ou serialização
- **Sinais**: o mesmo bloco (lista de status válidos, cálculo de atraso, serialização de entidade, regex de e-mail) repetido em 2+ lugares; constantes definidas e não usadas enquanto o literal é repetido.

### AP-16 · API deprecated
Compare a chamada com a versão declarada no manifesto. Reporte o substituto moderno na recomendação.

| Stack | Uso deprecated / removido | Equivalente moderno |
|---|---|---|
| Python ≥ 3.12 | `datetime.utcnow()`, `datetime.utcfromtimestamp()` | `datetime.now(timezone.utc)`, `datetime.fromtimestamp(ts, timezone.utc)` |
| Python ≥ 3.12 | adaptadores padrão de `datetime` do `sqlite3` | adaptadores explícitos (`sqlite3.register_adapter`) ou ISO 8601 em texto |
| Python ≥ 3.12 | `distutils`, `imp`, `asynchat`, `asyncore` | `setuptools`/`packaging`, `importlib`, `asyncio` |
| Python | `pkg_resources` | `importlib.metadata`, `importlib.resources` |
| SQLAlchemy 2.x / Flask-SQLAlchemy 3.x | `Model.query.get(id)`, `session.query(M).get(id)` | `db.session.get(Model, id)` |
| SQLAlchemy 2.x | `Model.query.filter(...).all()` (API legada `Query`) | `db.session.execute(select(Model).where(...)).scalars()` |
| SQLAlchemy 2.x | `engine.execute(...)`, strings SQL cruas sem `text()` | `with engine.connect() as c: c.execute(text(...))` |
| Flask ≥ 2.3 | `@app.before_first_request`, `flask.json.JSONEncoder`, `app.json_encoder` | inicialização na factory / `with app.app_context()`, `app.json` provider |
| Flask ≥ 2.2 | `flask._app_ctx_stack`, `_request_ctx_stack` | `flask.g`, `flask.current_app` |
| Werkzeug | `werkzeug.contrib.*` | pacotes dedicados |
| Node.js | `new Buffer(x)` | `Buffer.from(x)` / `Buffer.alloc(n)` |
| Node.js | `url.parse()`, `querystring` | `new URL()`, `URLSearchParams` |
| Node.js | `fs.exists()` | `fs.existsSync()` / `fs.promises.access()` |
| Node.js | `crypto.createCipher()` | `crypto.createCipheriv()` |
| Node.js | `util.isArray()` e demais `util.is*` | `Array.isArray()`, `typeof` |
| Express 4 → 5 | `req.param()`, `res.send(status, body)`, `res.json(status, body)`, `app.del()`, `res.sendfile()` | `req.params`/`req.query`, `res.status(s).send(b)`, `app.delete()`, `res.sendFile()` |
| Express | pacote `body-parser` para JSON | `express.json()` |
| npm | pacote `request` | `fetch` nativo (Node ≥ 18) |

### AP-17 · Efeito colateral acoplado ao fluxo HTTP
- **Sinais**: envio de e-mail/SMS/push simulado com `print` dentro do handler; `smtplib.SMTP(` chamado de forma síncrona no request; escrita em cache global após resposta; auditoria gravada em callback que não trata erro.

## LOW

### AP-18 · Magic numbers e literais de domínio
- **Sinais**: limites numéricos soltos (`len(x) > 200`, `p >= 1 and p <= 5`, `faturamento > 10000`, `* 0.1`), listas literais de status/categorias repetidas, códigos mágicos de cartão (`startsWith("4")`).

### AP-19 · Nomes opacos
- **Sinais**: variáveis de 1–3 letras fora de laços curtos (`u`, `e`, `p`, `cc`, `cid`), sufixos numéricos (`cursor2`, `cursor3`, `p1..p5`), `self = this`, nomes que mentem sobre o conteúdo (`badCrypto`, `logAndCache` fazendo duas coisas), parâmetro `id` sombreando built-in.

### AP-20 · `print`/`console.log` como log
- **Sinais**: `print(`/`console.log(` em código de servidor; concatenação de strings em mensagens; banners de inicialização. Substituto: `logging`/logger com níveis e parâmetros.

### AP-21 · Imports e código mortos
- **Sinais**: `import os, sys, json` sem uso; funções/constantes nunca referenciadas; variáveis exportadas não usadas (`totalRevenue`); métodos de validação no model não chamados.

## Calibração e cobertura

1. Calibre pelo impacto comprovável naquele caminho de código: um padrão pode subir (debug exposto → CRITICAL) ou descer (God File sem roteamento → HIGH) com justificativa explícita no finding.
2. Um mesmo trecho pode gerar findings de padrões diferentes (ex.: `to_dict` com senha = AP-04; `md5` no mesmo model = AP-05).
3. Antes de fechar a Fase 2, confirme que buscou: literais de segredo (AP-01), concatenação em SQL (AP-02), hash de senha (AP-05), `debug=True` (AP-11), consultas em laço (AP-12), captura ampla (AP-14) e a tabela de APIs deprecated (AP-16) em todos os arquivos.
4. Diferencie falha confirmada de hipótese; hipóteses vão para "Limites do diagnóstico" do relatório, não para a lista de findings.
