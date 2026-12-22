from flask import jsonify, request
from werkzeug.exceptions import BadRequest

from models import catalogo


def _produto_validado(dados):
    if not dados:
        raise BadRequest("Dados inválidos")
    if "nome" not in dados:
        raise BadRequest("Nome é obrigatório")
    if "preco" not in dados:
        raise BadRequest("Preço é obrigatório")
    if "estoque" not in dados:
        raise BadRequest("Estoque é obrigatório")

    nome = dados["nome"]
    descricao = dados.get("descricao", "")
    preco = dados["preco"]
    estoque = dados["estoque"]
    categoria = dados.get("categoria", "geral")

    if preco < 0:
        raise BadRequest("Preço não pode ser negativo")
    if estoque < 0:
        raise BadRequest("Estoque não pode ser negativo")
    return nome, descricao, preco, estoque, categoria


def listar_produtos():
    return jsonify({"dados": catalogo.get_todos_produtos(), "sucesso": True}), 200


def buscar_produto(produto_id):
    produto = catalogo.get_produto_por_id(produto_id)
    if not produto:
        return jsonify({"erro": "Produto não encontrado", "sucesso": False}), 404
    return jsonify({"dados": produto, "sucesso": True}), 200


def criar_produto():
    nome, descricao, preco, estoque, categoria = _produto_validado(request.get_json())
    if len(nome) < catalogo.NOME_MIN:
        return jsonify({"erro": "Nome muito curto"}), 400
    if len(nome) > catalogo.NOME_MAX:
        return jsonify({"erro": "Nome muito longo"}), 400
    if categoria not in catalogo.CATEGORIAS_VALIDAS:
        validas = list(catalogo.CATEGORIAS_VALIDAS)
        return jsonify({"erro": "Categoria inválida. Válidas: " + str(validas)}), 400

    novo_id = catalogo.criar_produto(nome, descricao, preco, estoque, categoria)
    return (
        jsonify({"dados": {"id": novo_id}, "sucesso": True, "mensagem": "Produto criado"}),
        201,
    )


def atualizar_produto(produto_id):
    dados = request.get_json()
    if not catalogo.get_produto_por_id(produto_id):
        return jsonify({"erro": "Produto não encontrado"}), 404

    nome, descricao, preco, estoque, categoria = _produto_validado(dados)
    catalogo.atualizar_produto(produto_id, nome, descricao, preco, estoque, categoria)
    return jsonify({"sucesso": True, "mensagem": "Produto atualizado"}), 200


def deletar_produto(produto_id):
    if not catalogo.get_produto_por_id(produto_id):
        return jsonify({"erro": "Produto não encontrado"}), 404

    catalogo.deletar_produto(produto_id)
    return jsonify({"sucesso": True, "mensagem": "Produto deletado"}), 200


def buscar_produtos():
    termo = request.args.get("q", "")
    categoria = request.args.get("categoria", None)
    preco_min = request.args.get("preco_min", None)
    preco_max = request.args.get("preco_max", None)

    if preco_min:
        preco_min = float(preco_min)
    if preco_max:
        preco_max = float(preco_max)

    resultados = catalogo.buscar_produtos(termo, categoria, preco_min, preco_max)
    return (
        jsonify({"dados": resultados, "total": len(resultados), "sucesso": True}),
        200,
    )
