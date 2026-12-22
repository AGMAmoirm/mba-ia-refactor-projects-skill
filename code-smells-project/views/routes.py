from flask import Blueprint, jsonify
from controllers import pedidos, produtos, sistema, usuarios

routes = Blueprint("loja", __name__)

routes.add_url_rule(
    "/produtos", "listar_produtos", produtos.listar_produtos, methods=["GET"]
)
routes.add_url_rule(
    "/produtos/busca", "buscar_produtos", produtos.buscar_produtos, methods=["GET"]
)
routes.add_url_rule(
    "/produtos/<int:produto_id>", "buscar_produto", produtos.buscar_produto, methods=["GET"]
)
routes.add_url_rule(
    "/produtos", "criar_produto", produtos.criar_produto, methods=["POST"]
)
routes.add_url_rule(
    "/produtos/<int:produto_id>",
    "atualizar_produto",
    produtos.atualizar_produto,
    methods=["PUT"],
)
routes.add_url_rule(
    "/produtos/<int:produto_id>",
    "deletar_produto",
    produtos.deletar_produto,
    methods=["DELETE"],
)

routes.add_url_rule(
    "/usuarios", "listar_usuarios", usuarios.listar_usuarios, methods=["GET"]
)
routes.add_url_rule(
    "/usuarios/<int:usuario_id>", "buscar_usuario", usuarios.buscar_usuario, methods=["GET"]
)
routes.add_url_rule(
    "/usuarios", "criar_usuario", usuarios.criar_usuario, methods=["POST"]
)
routes.add_url_rule("/login", "login", usuarios.login, methods=["POST"])

routes.add_url_rule(
    "/pedidos", "criar_pedido", pedidos.criar_pedido, methods=["POST"]
)
routes.add_url_rule(
    "/pedidos",
    "listar_todos_pedidos",
    pedidos.listar_todos_pedidos,
    methods=["GET"],
)
routes.add_url_rule(
    "/pedidos/usuario/<int:usuario_id>",
    "listar_pedidos_usuario",
    pedidos.listar_pedidos_usuario,
    methods=["GET"],
)
routes.add_url_rule(
    "/pedidos/<int:pedido_id>/status",
    "atualizar_status_pedido",
    pedidos.atualizar_status_pedido,
    methods=["PUT"],
)

routes.add_url_rule(
    "/relatorios/vendas",
    "relatorio_vendas",
    pedidos.relatorio_vendas,
    methods=["GET"],
)

routes.add_url_rule(
    "/health", "health_check", sistema.health_check, methods=["GET"]
)


@routes.route("/")
def index():
    return jsonify(
        {
            "mensagem": "Bem-vindo à API da Loja",
            "versao": "1.0.0",
            "endpoints": {
                "produtos": "/produtos",
                "usuarios": "/usuarios",
                "pedidos": "/pedidos",
                "login": "/login",
                "relatorios": "/relatorios/vendas",
                "health": "/health",
            },
        }
    )


@routes.post("/admin/query")
@routes.post("/admin/reset-db")
def maintenance_disabled():
    return jsonify(erro="Manutenção indisponível por HTTP"), 403
