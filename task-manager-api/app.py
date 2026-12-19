from flask import Flask
from flask_cors import CORS
from database import db
from routes.task_routes import task_bp
from routes.user_routes import user_bp
from routes.report_routes import report_bp
import datetime
import config
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.exceptions import HTTPException

app = Flask(__name__)

app.config.from_object(config)

CORS(app)
db.init_app(app)

app.register_blueprint(task_bp)
app.register_blueprint(user_bp)
app.register_blueprint(report_bp)

@app.route('/health')
def health():
    return {'status': 'ok', 'timestamp': str(datetime.datetime.now())}

@app.route('/')
def index():
    return {'message': 'Task Manager API', 'version': '1.0'}

@app.errorhandler(Exception)
def handle_failure(error):
    if isinstance(error, HTTPException):
        return {"error": error.name}, error.code
    if isinstance(error, SQLAlchemyError):
        db.session.rollback()
    app.logger.error("Falha interna: %s", type(error).__name__)
    return {"error": "Erro interno"}, 500


with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=config.PORT)
