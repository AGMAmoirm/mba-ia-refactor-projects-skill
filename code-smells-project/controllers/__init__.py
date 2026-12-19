from werkzeug.exceptions import BadRequest
from flask import request, jsonify
from models import catalogo, usuarios, pedidos


def listar_produtos():
    produtos = catalogo.get_todos_produtos()
    return jsonify({"dados": produtos, "sucesso": True}), 200


def buscar_produto(id):
    produto = catalogo.get_produto_por_id(id)
    if produto:
        return jsonify({"dados": produto, "sucesso": True}), 200
    else:
        return jsonify({"erro": "Produto não encontrado", "sucesso": False}), 404


def produto_validado(dados):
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


def criar_produto():
    dados = request.get_json()

    nome, descricao, preco, estoque, categoria = produto_validado(dados)
    if len(nome) < 2:
        return jsonify({"erro": "Nome muito curto"}), 400
    if len(nome) > 200:
        return jsonify({"erro": "Nome muito longo"}), 400

    categorias_validas = [
        "informatica",
        "moveis",
        "vestuario",
        "geral",
        "eletronicos",
        "livros",
    ]
    if categoria not in categorias_validas:
        return (
            jsonify(
                {"erro": "Categoria inválida. Válidas: " + str(categorias_validas)}
            ),
            400,
        )

    id = catalogo.criar_produto(nome, descricao, preco, estoque, categoria)
    return (
        jsonify({"dados": {"id": id}, "sucesso": True, "mensagem": "Produto criado"}),
        201,
    )


def atualizar_produto(id):
    dados = request.get_json()

    produto_existente = catalogo.get_produto_por_id(id)
    if not produto_existente:
        return jsonify({"erro": "Produto não encontrado"}), 404

    nome, descricao, preco, estoque, categoria = produto_validado(dados)

    catalogo.atualizar_produto(id, nome, descricao, preco, estoque, categoria)
    return jsonify({"sucesso": True, "mensagem": "Produto atualizado"}), 200


def deletar_produto(id):

    produto = catalogo.get_produto_por_id(id)
    if not produto:
        return jsonify({"erro": "Produto não encontrado"}), 404

    catalogo.deletar_produto(id)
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


def listar_usuarios():
    lista = usuarios.get_todos_usuarios()

    return jsonify({"dados": lista, "sucesso": True}), 200


def buscar_usuario(id):
    usuario = usuarios.get_usuario_por_id(id)
    if usuario:
        return jsonify({"dados": usuario, "sucesso": True}), 200
    else:
        return jsonify({"erro": "Usuário não encontrado"}), 404


def criar_usuario():
    dados = request.get_json()

    if not dados:
        return jsonify({"erro": "Dados inválidos"}), 400

    nome = dados.get("nome", "")
    email = dados.get("email", "")
    senha = dados.get("senha", "")

    if not nome or not email or not senha:
        return jsonify({"erro": "Nome, email e senha são obrigatórios"}), 400

    id = usuarios.criar_usuario(nome, email, senha)
    return jsonify({"dados": {"id": id}, "sucesso": True}), 201


def login():
    dados = request.get_json()
    email = dados.get("email", "")
    senha = dados.get("senha", "")

    if not email or not senha:
        return jsonify({"erro": "Email e senha são obrigatórios"}), 400

    usuario = usuarios.login_usuario(email, senha)
    if usuario:

        return jsonify({"dados": usuario, "sucesso": True, "mensagem": "Login OK"}), 200
    else:
        return jsonify({"erro": "Email ou senha inválidos", "sucesso": False}), 401


def criar_pedido():
    dados = request.get_json()

    if not dados:
        return jsonify({"erro": "Dados inválidos"}), 400

    usuario_id = dados.get("usuario_id")
    itens = dados.get("itens", [])

    if not usuario_id:
        return jsonify({"erro": "Usuario ID é obrigatório"}), 400
    if not itens or len(itens) == 0:
        return jsonify({"erro": "Pedido deve ter pelo menos 1 item"}), 400

    resultado = pedidos.criar_pedido(usuario_id, itens)

    if "erro" in resultado:
        return jsonify({"erro": resultado["erro"], "sucesso": False}), 400

    return (
        jsonify(
            {
                "dados": resultado,
                "sucesso": True,
                "mensagem": "Pedido criado com sucesso",
            }
        ),
        201,
    )


def listar_pedidos_usuario(usuario_id):
    lista = pedidos.get_todos_pedidos(usuario_id)
    return jsonify({"dados": lista, "sucesso": True}), 200


def listar_todos_pedidos():

    lista = pedidos.get_todos_pedidos()
    return jsonify({"dados": lista, "sucesso": True}), 200


def atualizar_status_pedido(pedido_id):
    dados = request.get_json()
    novo_status = dados.get("status", "")

    if novo_status not in ["pendente", "aprovado", "enviado", "entregue", "cancelado"]:
        return jsonify({"erro": "Status inválido"}), 400

    pedidos.atualizar_status_pedido(pedido_id, novo_status)

    return jsonify({"sucesso": True, "mensagem": "Status atualizado"}), 200


def relatorio_vendas():
    relatorio = pedidos.relatorio_vendas()
    return jsonify({"dados": relatorio, "sucesso": True}), 200


def health_check():
    return jsonify(
        status="ok", database="connected", counts=catalogo.contadores(), versao="1.0.0"
    )
