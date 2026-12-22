from flask import jsonify

from models import catalogo


def health_check():
    return jsonify(
        status="ok", database="connected", counts=catalogo.contadores(), versao="1.0.0"
    )
