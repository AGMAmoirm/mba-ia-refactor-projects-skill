# Fase 3 · Playbook de refatoração

Cada transformação traz: quando aplicar (IDs do catálogo), código **antes/depois** em Python e/ou JavaScript e como validar. Adapte nomes à biblioteca do projeto; mantenha URLs, métodos e nomes de campos JSON.

Ordem recomendada: T-01 → T-15 → T-02 → T-04/T-05 → T-08/T-09 → T-03/T-06/T-07 → T-10 → T-11/T-12 → T-13 → T-14.

---

## T-01 · Extrair segredos e configuração para o ambiente (AP-01, AP-11)

Python (Flask), antes:

```python
app = Flask(__name__)
app.config["SECRET_KEY"] = "chave-fixa-no-codigo"
app.config["DEBUG"] = True
app.run(host="0.0.0.0", port=5000, debug=True)
```

Depois, `config.py`:

```python
import os
import secrets

SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)  # efêmera se ausente
DEBUG = os.getenv("FLASK_DEBUG", "0") == "1"
DATABASE = os.getenv("DATABASE_PATH", "app.db")
PORT = int(os.getenv("PORT", "5000"))
```

```python
import config

app = Flask(__name__)
app.config.from_object(config)
app.run(host="0.0.0.0", port=config.PORT)  # debug vem da config, desligado por padrão
```

JavaScript (Node), antes:

```javascript
const config = { dbPass: "senha-literal", paymentGatewayKey: "pk_live_xxx", port: 3000 };
module.exports = { config };
```

Depois, `src/config.js`:

```javascript
function required(name) {
  const value = process.env[name];
  if (!value) throw new Error(`Variável de ambiente ${name} não definida`);
  return value;
}

module.exports = {
  port: Number(process.env.PORT || 3000),
  databaseUrl: process.env.DATABASE_URL || ':memory:',
  // carregada só quando o gateway real for usado
  paymentGatewayKey: () => required('PAYMENT_GATEWAY_KEY'),
};
```

Validar: `grep` pelos literais removidos retorna vazio; a app sobe sem as variáveis opcionais e falha com mensagem clara se uma obrigatória faltar.

---

## T-02 · Parametrizar SQL (AP-02)

Python (`sqlite3`), antes:

```python
cursor.execute("SELECT * FROM usuarios WHERE email = '" + email + "' AND senha = '" + senha + "'")
query = "SELECT * FROM produtos WHERE 1=1"
if termo:
    query += " AND nome LIKE '%" + termo + "%'"
cursor.execute(query)
```

Depois:

```python
cursor.execute("SELECT id, nome, email, senha FROM usuarios WHERE email = ?", (email,))

clauses, params = ["1=1"], []
if termo:
    clauses.append("(nome LIKE ? OR descricao LIKE ?)")
    params += [f"%{termo}%", f"%{termo}%"]
cursor.execute(f"SELECT * FROM produtos WHERE {' AND '.join(clauses)}", params)
```

JavaScript (`sqlite3`), antes:

```javascript
db.all(`SELECT * FROM users WHERE email = '${req.body.email}'`, cb);
```

Depois:

```javascript
db.all('SELECT * FROM users WHERE email = ?', [req.body.email], cb);
```

Validar: busca com termo contendo apóstrofo (`O'Brien`) retorna 200 e resultado correto; login com credenciais válidas e inválidas mantém 200/401.

---

## T-03 · Quebrar God Class / God File em Model, Controller e Routes (AP-03)

JavaScript, antes (uma classe abre banco, cria schema, registra rotas e decide regras):

```javascript
class AppManager {
  constructor() { this.db = new sqlite3.Database(':memory:'); }
  initDb() { this.db.run('CREATE TABLE courses (...)'); }
  setupRoutes(app) {
    app.get('/api/courses/:id', (req, res) => {
      this.db.get('SELECT * FROM courses WHERE id = ?', [req.params.id], (err, row) => {
        if (!row) return res.status(404).send('Not found');
        res.json(row);
      });
    });
  }
}
```

Depois:

```javascript
// src/models/courseModel.js
function createCourseModel(db) {
  return { findById: (id) => db.get('SELECT id, title, price FROM courses WHERE id = ?', [id]) };
}
module.exports = { createCourseModel };

// src/controllers/courseController.js
function createCourseController({ courses }) {
  return {
    async show(req, res) {
      const course = await courses.findById(req.params.id);
      if (!course) return res.status(404).send('Not found');
      res.json(course);
    },
  };
}
module.exports = { createCourseController };

// src/routes.js
module.exports = (controller) => express.Router().get('/courses/:id', wrap(controller.show));
```

Python, antes (`models.py` com SQL, validação e formatação de 4 domínios; `app.py` com rotas e SQL):

```python
# app.py
@app.route("/admin/reset-db", methods=["POST"])
def reset_database():
    db = get_db(); db.execute("DELETE FROM pedidos"); db.commit()
```

Depois:

```python
# models/produto_model.py      -> SQL de produtos
# models/pedido_model.py       -> SQL + transação de pedidos
# controllers/produto_controller.py, controllers/pedido_controller.py
# views/routes.py              -> apenas add_url_rule por domínio
# app.py                       -> create_app(), blueprint, error handler
```

Validar: inventário de endpoints idêntico ao da Fase 1; nenhum arquivo de rota importa o driver do banco.

---

## T-04 · Hash forte de senha (AP-05)

Python, antes:

```python
import hashlib
def set_password(self, pwd):
    self.password = hashlib.md5(pwd.encode()).hexdigest()
def check_password(self, pwd):
    return self.password == hashlib.md5(pwd.encode()).hexdigest()
```

Depois (com migração transparente de hashes legados):

```python
import hashlib
from hmac import compare_digest
from werkzeug.security import generate_password_hash, check_password_hash

def set_password(self, pwd):
    self.password = generate_password_hash(pwd)

def check_password(self, pwd):
    if len(self.password) == 32:  # MD5 legado: aceita uma vez e regrava
        ok = compare_digest(self.password, hashlib.md5(pwd.encode()).hexdigest())
        if ok:
            self.set_password(pwd)
        return ok
    return check_password_hash(self.password, pwd)
```

JavaScript, antes:

```javascript
function badCrypto(pwd) { return Buffer.from(pwd).toString('base64').substring(0, 10); }
```

Depois:

```javascript
const { scryptSync, randomBytes, timingSafeEqual } = require('node:crypto');

function hashPassword(pwd) {
  const salt = randomBytes(16).toString('hex');
  return `${salt}:${scryptSync(pwd, salt, 64).toString('hex')}`;
}
function verifyPassword(pwd, stored) {
  const [salt, hash] = stored.split(':');
  return timingSafeEqual(Buffer.from(hash, 'hex'), scryptSync(pwd, salt, 64));
}
```

Validar: cadastro seguido de login com a mesma senha retorna sucesso; senha errada falha; a coluna não contém a senha nem MD5 para usuários novos.

---

## T-05 · Serializador público e logs sem dados sensíveis (AP-04)

Python, antes:

```python
def to_dict(self):
    return {"id": self.id, "email": self.email, "password": self.password}

return jsonify({"status": "ok", "secret_key": SECRET_KEY, "debug": True})
```

Depois:

```python
PUBLIC_FIELDS = ("id", "name", "email", "role", "active", "created_at")

def to_dict(self):
    return {field: getattr(self, field) for field in PUBLIC_FIELDS}

return jsonify({"status": "ok", "database": "connected"})
```

JavaScript, antes:

```javascript
console.log(`Processando cartão ${card} na chave ${config.paymentGatewayKey}`);
```

Depois:

```javascript
logger.info('checkout processado', { enrollmentId, status: paymentStatus });  // sem cartão, sem chave
```

Validar: nenhuma resposta JSON contém as chaves `password`, `senha`, `secret_key`; logs do checkout não contêm o número do cartão.

---

## T-06 · Mover regra de negócio do controller para o model (AP-07, AP-15)

Python, antes (mesmo cálculo repetido em 4 handlers):

```python
for t in tasks:
    if t.due_date:
        if t.due_date < datetime.utcnow():
            if t.status != "done" and t.status != "cancelled":
                data["overdue"] = True
```

Depois:

```python
# models/task.py
def is_overdue(self, now=None):
    now = now or utc_now()
    return self.due_date is not None and self.due_date < now and self.status not in CLOSED_STATUSES

# controllers/task.py
data = task.to_dict() | {"overdue": task.is_overdue()}
```

JavaScript, antes:

```javascript
app.post('/orders', (req, res) => {
  let total = 0;
  for (const i of req.body.items) total += i.price * i.qty;
  if (total > 1000) total *= 0.95;
  ...
});
```

Depois:

```javascript
// models/order.js
function computeTotal(items) {
  const gross = items.reduce((sum, i) => sum + i.price * i.qty, 0);
  return gross > DISCOUNT_THRESHOLD ? gross * (1 - DISCOUNT_RATE) : gross;
}
// controllers/orderController.js
const total = computeTotal(req.body.items);
```

Validar: os endpoints que expunham o valor calculado retornam o mesmo resultado para os mesmos dados (inclusive casos de fronteira).

---

## T-07 · Injeção de dependência e composition root (AP-08, AP-17)

JavaScript, antes:

```javascript
class CheckoutService {
  constructor() { this.db = new sqlite3.Database(':memory:'); this.mailer = new SmtpClient(); }
}
```

Depois:

```javascript
// src/app.js (composition root)
const store = await createStore(config.databaseUrl);
const notifier = createNotifier(config);
app.use('/api', routes(createCheckoutController({ store, notifier })));
```

Python, antes:

```python
class NotificationService:
    def __init__(self):
        self.email_password = "senha-literal"
        self.server = smtplib.SMTP("smtp.exemplo.com", 587)
```

Depois:

```python
class NotificationService:
    def __init__(self, smtp_factory, sender, password):
        self._smtp_factory, self._sender, self._password = smtp_factory, sender, password

# app.py
notifications = NotificationService(
    smtp_factory=lambda: smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT),
    sender=config.SMTP_USER,
    password=config.SMTP_PASSWORD,
)
```

Validar: a aplicação sobe sem acesso ao SMTP real; em teste, a fábrica pode ser trocada por um dublê.

---

## T-08 · Eliminar estado global mutável (AP-09)

Python (Flask), antes:

```python
db_connection = None

def get_db():
    global db_connection
    if db_connection is None:
        db_connection = sqlite3.connect("app.db", check_same_thread=False)
    return db_connection
```

Depois (uma conexão por requisição):

```python
from flask import g, current_app

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db

def close_db(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()

# app.py
app.teardown_appcontext(close_db)
```

JavaScript, antes:

```javascript
let globalCache = {};
let totalRevenue = 0;
function logAndCache(key, data) { globalCache[key] = data; }
```

Depois (estado encapsulado e injetado):

```javascript
function createCache() {
  const entries = new Map();
  return { set: (k, v) => entries.set(k, v), get: (k) => entries.get(k) };
}
// app.js
const cache = createCache();
const controller = createCheckoutController({ store, cache });
```

Validar: requisições concorrentes não compartilham cursor/transação; reiniciar a app não depende de variáveis de módulo.

---

## T-09 · Transação para escritas dependentes (AP-10)

Python (`sqlite3`), antes:

```python
cursor.execute("INSERT INTO pedidos (usuario_id, total) VALUES (?, ?)", (uid, total))
pedido_id = cursor.lastrowid
for item in itens:
    cursor.execute("INSERT INTO itens_pedido ...", (...))
    cursor.execute("UPDATE produtos SET estoque = estoque - ? WHERE id = ?", (...))
db.commit()
```

Depois:

```python
with db:  # BEGIN ... COMMIT, ou ROLLBACK se qualquer linha falhar
    cur = db.execute("INSERT INTO pedidos (usuario_id, total) VALUES (?, ?)", (uid, total))
    pedido_id = cur.lastrowid
    for item in itens:
        db.execute("INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) VALUES (?, ?, ?, ?)",
                   (pedido_id, item["produto_id"], item["quantidade"], item["preco"]))
        updated = db.execute("UPDATE produtos SET estoque = estoque - ? WHERE id = ? AND estoque >= ?",
                             (item["quantidade"], item["produto_id"], item["quantidade"])).rowcount
        if updated == 0:
            raise EstoqueInsuficiente(item["produto_id"])
```

JavaScript (`sqlite3` com promises), antes:

```javascript
db.run('INSERT INTO enrollments ...', [u, c], function () {
  db.run('INSERT INTO payments ...', [this.lastID, price], () => res.json({ ok: true }));
});
```

Depois:

```javascript
await exec('BEGIN');
try {
  const enrollmentId = await run('INSERT INTO enrollments(user_id, course_id) VALUES (?, ?)', [userId, courseId]);
  await run("INSERT INTO payments(enrollment_id, amount, status) VALUES (?, ?, 'PAID')", [enrollmentId, price]);
  await exec('COMMIT');
  return enrollmentId;
} catch (error) {
  await exec('ROLLBACK');
  throw error;
}
```

Validar: forçar falha na segunda escrita (ex.: constraint) e conferir que a primeira não persistiu.

---

## T-10 · Eliminar N+1 (AP-12)

Python (SQL cru), antes:

```python
for row in pedidos:
    cursor2.execute("SELECT * FROM itens_pedido WHERE pedido_id = " + str(row["id"]))
    for item in cursor2.fetchall():
        cursor3.execute("SELECT nome FROM produtos WHERE id = " + str(item["produto_id"]))
```

Depois:

```python
rows = db.execute("""
    SELECT p.id, p.status, p.total, i.produto_id, i.quantidade, i.preco_unitario,
           COALESCE(pr.nome, 'Desconhecido') AS produto_nome
    FROM pedidos p
    LEFT JOIN itens_pedido i ON i.pedido_id = p.id
    LEFT JOIN produtos pr ON pr.id = i.produto_id
    ORDER BY p.id
""").fetchall()
```

Python (SQLAlchemy), antes:

```python
for t in Task.query.all():
    user = User.query.get(t.user_id)
```

Depois:

```python
from sqlalchemy.orm import joinedload
tasks = db.session.execute(
    db.select(Task).options(joinedload(Task.user), joinedload(Task.category))
).scalars().all()
```

JavaScript, antes:

```javascript
courses.forEach((c) => db.all('SELECT * FROM enrollments WHERE course_id = ?', [c.id], ...));
```

Depois:

```javascript
const rows = await all(`
  SELECT c.id, c.title, e.id AS enrollment_id, u.name, p.amount, p.status
  FROM courses c
  LEFT JOIN enrollments e ON e.course_id = c.id
  LEFT JOIN users u ON u.id = e.user_id
  LEFT JOIN payments p ON p.enrollment_id = e.id`);
```

Validar: a resposta é idêntica (inclusive itens/cursos vazios) e o número de consultas por requisição passa a ser constante.

---

## T-11 · Error handler centralizado (AP-14)

Python (Flask), antes (repetido em todos os handlers):

```python
def listar():
    try:
        ...
    except Exception as e:
        return jsonify({"erro": str(e)}), 500
```

Depois:

```python
from werkzeug.exceptions import HTTPException

@app.errorhandler(Exception)
def handle_error(error):
    if isinstance(error, HTTPException):
        return jsonify(erro=error.description), error.code
    app.logger.exception("Falha interna")
    return jsonify(erro="Erro interno"), 500

def listar():
    return jsonify(dados=produto_model.listar()), 200
```

JavaScript (Express), antes:

```javascript
db.run('DELETE FROM users WHERE id = ?', [id], (err) => res.send('ok'));  // err ignorado
```

Depois:

```javascript
const wrap = (fn) => (req, res, next) => fn(req, res).catch(next);
router.delete('/users/:id', wrap(async (req, res) => { await users.remove(req.params.id); res.send('ok'); }));

app.use((error, req, res, next) => {
  logger.error(error);
  res.status(error.status || 500).json({ error: error.status ? error.message : 'Erro interno' });
});
```

Validar: provocar erro de banco retorna 500 com mensagem genérica, sem stack trace; erros 4xx mantêm a mensagem original.

---

## T-12 · Validação de entrada na borda (AP-13, AP-15)

Python, antes (criação valida, atualização não; listas copiadas):

```python
if data["status"] not in ["pending", "in_progress", "done", "cancelled"]:
    return jsonify({"error": "Status inválido"}), 400
if data["priority"] < 1 or data["priority"] > 5:
    ...
```

Depois:

```python
VALID_STATUSES = ("pending", "in_progress", "done", "cancelled")
MIN_PRIORITY, MAX_PRIORITY = 1, 5

def validate_task(data, partial=False):
    if not isinstance(data, dict):
        raise BadRequest("Dados inválidos")
    if not partial and not data.get("title"):
        raise BadRequest("Título é obrigatório")
    if "status" in data and data["status"] not in VALID_STATUSES:
        raise BadRequest("Status inválido")
    if "priority" in data:
        priority = int(data["priority"])
        if not MIN_PRIORITY <= priority <= MAX_PRIORITY:
            raise BadRequest("Prioridade deve ser entre 1 e 5")
    return data
```

JavaScript, antes:

```javascript
const { usr, eml, c_id, card } = req.body;
if (!usr || !eml) return res.status(400).send('Bad Request');
```

Depois:

```javascript
function parseCheckout(body) {
  const { usr: name, eml: email, c_id: courseId, card } = body ?? {};
  if (typeof name !== 'string' || typeof email !== 'string' || typeof card !== 'string' || !Number.isInteger(Number(courseId))) {
    throw Object.assign(new Error('Bad Request'), { status: 400 });
  }
  return { name, email, courseId: Number(courseId), card };
}
```

Validar: corpo vazio, tipo errado e valores fora da faixa retornam 400 tanto na criação quanto na atualização.

---

## T-13 · Substituir APIs deprecated (AP-16)

Python, antes:

```python
from datetime import datetime
created_at = db.Column(db.DateTime, default=datetime.utcnow)
user = User.query.get(user_id)
```

Depois:

```python
from datetime import datetime, timezone

def utc_now():
    # UTC sem tzinfo para manter compatibilidade com colunas DateTime "naive" já gravadas
    return datetime.now(timezone.utc).replace(tzinfo=None)

created_at = db.Column(db.DateTime, default=utc_now)
user = db.session.get(User, user_id)
```

JavaScript, antes:

```javascript
const buf = new Buffer(token, 'base64');
const { query } = url.parse(req.url, true);
res.send(404, 'Not found');
```

Depois:

```javascript
const buf = Buffer.from(token, 'base64');
const { searchParams } = new URL(req.url, 'http://localhost');
res.status(404).send('Not found');
```

Validar: executar com avisos ligados (`python -W error::DeprecationWarning`, `node --throw-deprecation`) e conferir que os endpoints continuam respondendo; formato das datas serializadas inalterado.

---

## T-14 · Constantes, nomes e logging (AP-18, AP-19, AP-20, AP-21)

Python, antes:

```python
print("Produto criado com ID: " + str(id))
if len(nome) > 200: ...
if faturamento > 10000: desconto = faturamento * 0.1
cursor2 = db.cursor()
import os, sys, json
```

Depois:

```python
import logging
logger = logging.getLogger(__name__)

MAX_NOME = 200
FAIXAS_DESCONTO = ((10_000, 0.10), (5_000, 0.05), (1_000, 0.02))

logger.info("Produto criado id=%s", produto_id)
if len(nome) > MAX_NOME: ...
desconto = next((faturamento * taxa for limite, taxa in FAIXAS_DESCONTO if faturamento > limite), 0)
itens_cursor = db.cursor()
```

JavaScript, antes:

```javascript
let u = req.body.usr; let e = req.body.eml; let cid = req.body.c_id;
const self = this;
console.log(`[LOG] Salvando no cache: ${key}`);
```

Depois:

```javascript
const { usr: userName, eml: userEmail, c_id: courseId } = req.body;  // contrato externo preservado
// funções/arrow functions dispensam `self = this`
logger.debug('cache atualizado', { key });
```

Validar: lint (`ruff`, `eslint`) sem imports não usados; testes de fronteira nos limites extraídos.

---

## T-15 · Desligar debug e proteger endpoints perigosos (AP-06, AP-11)

Python, antes:

```python
@app.route("/admin/query", methods=["POST"])
def executar_query():
    cursor.execute(request.get_json()["sql"])

@app.route("/admin/reset-db", methods=["POST"])
def reset_database():
    ...  # apaga todas as tabelas sem autenticação
```

Depois (preferir remover; se o contrato exigir a rota, responder 403 de forma explícita ou exigir papel administrativo):

```python
@routes.post("/admin/query")
@routes.post("/admin/reset-db")
def maintenance_disabled():
    return jsonify(erro="Manutenção indisponível por HTTP"), 403
```

JavaScript, antes:

```javascript
app.post('/admin/eval', (req, res) => res.json(eval(req.body.code)));
```

Depois:

```javascript
function requireAdmin(req, res, next) {
  if (req.user?.role !== 'admin') return res.status(403).json({ error: 'Forbidden' });
  next();
}
// rota de eval removida; operações administrativas restantes exigem requireAdmin
```

Validar: as rotas perigosas retornam 403/404 e nenhum dado é alterado; `debug` é `False` sem variável de ambiente explícita.
