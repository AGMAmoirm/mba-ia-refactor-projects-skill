from database import get_db

STATUS_VALIDOS = ("pendente", "aprovado", "enviado", "entregue", "cancelado")
# (faturamento mínimo exclusivo, taxa de desconto), da maior faixa para a menor
FAIXAS_DESCONTO = ((10000, 0.10), (5000, 0.05), (1000, 0.02))


def calcular_desconto(faturamento):
    for limite, taxa in FAIXAS_DESCONTO:
        if faturamento > limite:
            return faturamento * taxa
    return 0


def relatorio_vendas():
    db = get_db()
    cursor = db.cursor()

    cursor.execute("SELECT COUNT(*) FROM pedidos")
    total_pedidos = cursor.fetchone()[0]

    cursor.execute("SELECT SUM(total) FROM pedidos")
    faturamento = cursor.fetchone()[0]
    if faturamento is None:
        faturamento = 0

    cursor.execute("SELECT COUNT(*) FROM pedidos WHERE status = 'pendente'")
    pendentes = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM pedidos WHERE status = 'aprovado'")
    aprovados = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM pedidos WHERE status = 'cancelado'")
    cancelados = cursor.fetchone()[0]

    desconto = calcular_desconto(faturamento)

    return {
        "total_pedidos": total_pedidos,
        "faturamento_bruto": round(faturamento, 2),
        "desconto_aplicavel": round(desconto, 2),
        "faturamento_liquido": round(faturamento - desconto, 2),
        "pedidos_pendentes": pendentes,
        "pedidos_aprovados": aprovados,
        "pedidos_cancelados": cancelados,
        "ticket_medio": (
            round(faturamento / total_pedidos, 2) if total_pedidos > 0 else 0
        ),
    }


def criar_pedido(usuario_id, itens):
    with get_db() as db:
        db.execute("BEGIN IMMEDIATE")
        total = 0
        lines = []
        remaining = {}
        for item in itens:
            pid = int(item["produto_id"])
            quantity = item["quantidade"]
            if type(quantity) is not int or quantity <= 0:
                return {"erro": "Quantidade inválida"}
            product = db.execute(
                "SELECT nome, preco, estoque FROM produtos WHERE id=?", (pid,)
            ).fetchone()
            if not product:
                return {"erro": f"Produto {pid} não encontrado"}
            remaining[pid] = remaining.get(pid, product["estoque"]) - quantity
            if remaining[pid] < 0:
                return {"erro": "Estoque insuficiente para " + product["nome"]}
            total += product["preco"] * quantity
            lines.append((pid, quantity, product["preco"]))
        order_id = db.execute(
            "INSERT INTO pedidos(usuario_id,total) VALUES (?,?)", (usuario_id, total)
        ).lastrowid
        db.executemany(
            "INSERT INTO itens_pedido(pedido_id,produto_id,quantidade,preco_unitario) VALUES (?,?,?,?)",
            [(order_id, *line) for line in lines],
        )
        db.executemany(
            "UPDATE produtos SET estoque=? WHERE id=?",
            [(stock, pid) for pid, stock in remaining.items()],
        )
    return {"pedido_id": order_id, "total": total}


def get_todos_pedidos(usuario_id=None):
    sql = """
        SELECT p.*, i.produto_id, i.quantidade, i.preco_unitario, c.nome AS produto_nome
        FROM pedidos p LEFT JOIN itens_pedido i ON i.pedido_id=p.id
        LEFT JOIN produtos c ON c.id=i.produto_id
        WHERE ? IS NULL OR p.usuario_id=? ORDER BY p.id,i.id
    """
    pedidos = {}
    for row in get_db().execute(sql, (usuario_id, usuario_id)):
        if row["id"] not in pedidos:
            data = {
                key: row[key]
                for key in ("id", "usuario_id", "status", "total", "criado_em")
            }
            pedidos[row["id"]] = dict(data, itens=[])
        if row["produto_id"] is not None:
            pedidos[row["id"]]["itens"].append(
                {
                    "produto_id": row["produto_id"],
                    "produto_nome": row["produto_nome"] or "Desconhecido",
                    "quantidade": row["quantidade"],
                    "preco_unitario": row["preco_unitario"],
                }
            )
    return list(pedidos.values())


def atualizar_status_pedido(pedido_id, novo_status):
    with get_db() as db:
        db.execute("UPDATE pedidos SET status=? WHERE id=?", (novo_status, pedido_id))
