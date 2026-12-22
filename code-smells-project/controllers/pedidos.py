from flask import jsonify, request

from models import pedidos


def criar_pedido():
    dados = request.get_json()
    if not dados:
        return jsonify({"erro": "Dados inválidos"}), 400

    usuario_id = dados.get("usuario_id")
    itens = dados.get("itens", [])
    if not usuario_id:
        return jsonify({"erro": "Usuario ID é obrigatório"}), 400
    if not itens:
        return jsonify({"erro": "Pedido deve ter pelo menos 1 item"}), 400

    resultado = pedidos.criar_pedido(usuario_id, itens)
    if "erro" in resultado:
        return jsonify({"erro": resultado["erro"], "sucesso": False}), 400

    return (
        jsonify({"dados": resultado, "sucesso": True, "mensagem": "Pedido criado com sucesso"}),
        201,
    )


def listar_pedidos_usuario(usuario_id):
    return jsonify({"dados": pedidos.get_todos_pedidos(usuario_id), "sucesso": True}), 200


def listar_todos_pedidos():
    return jsonify({"dados": pedidos.get_todos_pedidos(), "sucesso": True}), 200


def atualizar_status_pedido(pedido_id):
    novo_status = request.get_json().get("status", "")
    if novo_status not in pedidos.STATUS_VALIDOS:
        return jsonify({"erro": "Status inválido"}), 400

    pedidos.atualizar_status_pedido(pedido_id, novo_status)
    return jsonify({"sucesso": True, "mensagem": "Status atualizado"}), 200


def relatorio_vendas():
    return jsonify({"dados": pedidos.relatorio_vendas(), "sucesso": True}), 200
