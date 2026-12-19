import config
from flask import Flask, jsonify
from flask_cors import CORS
from werkzeug.exceptions import HTTPException
from database import initialize, close_db
from views.routes import routes

app = Flask(__name__)
app.config.from_object(config)
CORS(app)
app.register_blueprint(routes)
app.teardown_appcontext(close_db)
with app.app_context():
    initialize()


@app.errorhandler(Exception)
def handle_error(error):
    if isinstance(error, HTTPException):
        return jsonify(erro=error.description), error.code
    if isinstance(error, (ValueError, TypeError, KeyError)):
        return jsonify(erro="Dados inválidos"), 400
    app.logger.error("Falha interna: %s", type(error).__name__)
    return jsonify(erro="Erro interno"), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=config.PORT)
