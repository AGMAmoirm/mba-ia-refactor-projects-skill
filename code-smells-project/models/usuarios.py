from hmac import compare_digest
from werkzeug.security import check_password_hash, generate_password_hash
from database import get_db

PUBLIC = "SELECT id,nome,email,tipo,criado_em FROM usuarios"


def get_todos_usuarios():
    return [dict(row) for row in get_db().execute(PUBLIC)]


def get_usuario_por_id(usuario_id):
    row = get_db().execute(PUBLIC + " WHERE id=?", (usuario_id,)).fetchone()
    return dict(row) if row else None


def criar_usuario(nome, email, senha, tipo="cliente"):
    with get_db() as db:
        return db.execute(
            "INSERT INTO usuarios(nome,email,senha,tipo) VALUES (?,?,?,?)",
            (nome, email, generate_password_hash(senha), tipo),
        ).lastrowid


def login_usuario(email, senha):
    db = get_db()
    rows = db.execute(
        "SELECT id,nome,email,tipo,senha FROM usuarios WHERE email=?", (email,)
    )
    for row in rows:
        stored = row["senha"]
        if stored.startswith(("scrypt:", "pbkdf2:")):
            if not check_password_hash(stored, senha):
                continue
        elif compare_digest(stored.encode(), senha.encode()):
            with db:
                db.execute(
                    "UPDATE usuarios SET senha=? WHERE id=?",
                    (generate_password_hash(senha), row["id"]),
                )
        else:
            continue
        return {key: row[key] for key in ("id", "nome", "email", "tipo")}
    return None
