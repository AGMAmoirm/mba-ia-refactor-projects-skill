from database import get_db

NOME_MIN = 2
NOME_MAX = 200
CATEGORIAS_VALIDAS = (
    "informatica",
    "moveis",
    "vestuario",
    "geral",
    "eletronicos",
    "livros",
)


def contadores():
    db = get_db()
    return {
        name: db.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
        for name in ("produtos", "usuarios", "pedidos")
    }


def get_todos_produtos():
    return buscar_produtos("")


def get_produto_por_id(produto_id):
    row = get_db().execute("SELECT * FROM produtos WHERE id=?", (produto_id,)).fetchone()
    return dict(row) if row else None


def criar_produto(nome, descricao, preco, estoque, categoria):
    with get_db() as db:
        return db.execute(
            "INSERT INTO produtos(nome,descricao,preco,estoque,categoria) VALUES (?,?,?,?,?)",
            (nome, descricao, preco, estoque, categoria),
        ).lastrowid


def atualizar_produto(produto_id, nome, descricao, preco, estoque, categoria):
    with get_db() as db:
        db.execute(
            "UPDATE produtos SET nome=?,descricao=?,preco=?,estoque=?,categoria=? WHERE id=?",
            (nome, descricao, preco, estoque, categoria, produto_id),
        )


def deletar_produto(produto_id):
    with get_db() as db:
        db.execute("DELETE FROM produtos WHERE id=?", (produto_id,))


def buscar_produtos(termo, categoria=None, preco_min=None, preco_max=None):
    query = "SELECT * FROM produtos WHERE 1=1"
    values = []
    if termo:
        query += " AND (nome LIKE ? OR descricao LIKE ?)"
        values.extend([f"%{termo}%"] * 2)
    for condition, value in (
        ("categoria=?", categoria),
        ("preco>=?", preco_min),
        ("preco<=?", preco_max),
    ):
        if value is not None and value != "":
            query += " AND " + condition
            values.append(value)
    return [dict(row) for row in get_db().execute(query, values)]
