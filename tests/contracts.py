"""Smoke tests for disposable databases. Run from the repository root."""

import json
import os
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from uuid import uuid4

baseline = "--baseline" in sys.argv
email = f"{uuid4().hex}@example.org"


def call(port, path, method="GET", body=None, expected=200):
    payload = json.dumps(body).encode() if body is not None else None
    request = Request(
        f"http://127.0.0.1:{port}{path}",
        data=payload,
        method=method,
        headers={"Content-Type": "application/json"},
    )
    try:
        response = urlopen(request, timeout=10)
    except HTTPError as error:
        response = error
    with response:
        print(port, method, path, response.status)
        assert response.status == expected, (method, path, response.status, expected)
        if response.headers.get_content_type() == "application/json":
            data = json.load(response)
            if not baseline:
                for field in ("senha", "password", "secret_key"):
                    assert f'"{field}":' not in json.dumps(data)
            return data


def shop():
    port = os.getenv("LOJA_PORT", "8431")
    call(port, "/")
    assert call(port, "/health")["status"] == "ok"
    product = dict(nome="Caderno", preco=15, estoque=4, categoria="geral")
    pid = call(port, "/produtos", "POST", product, 201)["dados"]["id"]
    call(port, "/produtos")
    assert call(port, "/produtos/busca?q=Caderno")["total"] >= 1
    call(port, f"/produtos/{pid}", "PUT", dict(product, preco=20))
    user = dict(nome="Teste", email=email, senha="teste-demo")
    uid = call(port, "/usuarios", "POST", user, 201)["dados"]["id"]
    call(port, "/usuarios")
    call(port, f"/usuarios/{uid}")
    assert call(port, "/login", "POST", user)["dados"]["id"] == uid
    call(port, "/login", "POST", dict(user, senha="errada"), 401)
    order = dict(usuario_id=uid, itens=[dict(produto_id=pid, quantidade=2)])
    result = call(port, "/pedidos", "POST", order, 201)["dados"]
    assert result["total"] == 40
    assert call(port, f"/produtos/{pid}")["dados"]["estoque"] == 2
    oid = result["pedido_id"]
    call(port, f"/pedidos/{oid}/status", "PUT", {"status": "aprovado"})
    assert call(port, f"/pedidos/usuario/{uid}")["dados"][0]["status"] == "aprovado"
    assert call(port, "/pedidos")["dados"][-1]["itens"][0]["produto_nome"] == "Caderno"
    call(port, "/relatorios/vendas")
    if not baseline:
        call(port, "/admin/reset-db", "POST", {}, 403)
        call(port, "/admin/query", "POST", {}, 403)
        call(port, "/pedidos", "POST", dict(order, itens=order["itens"] * 2), 400)
        assert call(port, f"/produtos/{pid}")["dados"]["estoque"] == 2
    call(port, f"/produtos/{pid}", "DELETE")
    call(port, f"/produtos/{pid}", expected=404)


def courses():
    port = os.getenv("CURSOS_PORT", "8432")
    report = "/api/admin/financial-report"
    start = sum(c["revenue"] for c in call(port, report))
    body = dict(usr="Teste", eml=email, pwd="teste-demo", c_id=2, card="4-demo")
    call(port, "/api/checkout", "POST", dict(body, card="recusa"), 400)
    call(port, "/api/checkout", "POST", dict(body, c_id=999), 404)
    assert call(port, "/api/checkout", "POST", body)["enrollment_id"]
    assert sum(c["revenue"] for c in call(port, report)) == start + 497
    call(port, "/api/users/2", "DELETE")
    assert sum(c["revenue"] for c in call(port, report)) == start + 497


def tasks():
    port = os.getenv("TAREFAS_PORT", "8433")
    call(port, "/")
    assert call(port, "/health")["status"] == "ok"
    user = dict(name="Teste", email=email, password="teste-demo")
    uid = call(port, "/users", "POST", user, 201)["id"]
    call(port, "/users")
    call(port, f"/users/{uid}")
    call(port, f"/users/{uid}", "PUT", {"name": "Alterado"})
    call(port, "/login", "POST", user)
    cid = call(port, "/categories", "POST", {"name": email}, 201)["id"]
    call(port, "/categories")
    call(port, f"/categories/{cid}", "PUT", {"name": "Grupo" + email[:8]})
    body = dict(title="Revisar", user_id=uid, category_id=cid, due_date="2020-01-01")
    tid = call(port, "/tasks", "POST", body, 201)["id"]
    assert any(
        t["id"] == tid and t["user_name"] == "Alterado" and t["overdue"]
        for t in call(port, "/tasks")
    )
    call(port, f"/tasks/{tid}", "PUT", {"status": "done"})
    updated = call(port, f"/tasks/{tid}")
    assert updated["status"] == "done" and not updated["overdue"]
    assert call(port, f"/users/{uid}/tasks")
    assert call(port, "/tasks/search?q=Revisar")
    call(port, "/tasks/stats")
    call(port, "/reports/summary")
    call(port, f"/reports/user/{uid}")
    call(port, f"/tasks/{tid}", "DELETE")
    call(port, f"/categories/{cid}", "DELETE")
    call(port, f"/users/{uid}", "DELETE")
    call(port, f"/users/{uid}", expected=404)


if __name__ == "__main__":
    for scenario in (shop, courses, tasks):
        scenario()
        print("OK", scenario.__name__)
