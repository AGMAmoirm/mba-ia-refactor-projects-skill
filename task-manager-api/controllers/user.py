from itsdangerous import URLSafeTimedSerializer
from flask import current_app
from sqlalchemy.orm import selectinload
from sqlalchemy.exc import SQLAlchemyError
from flask import request, jsonify
from database import db
from models.user import User
from models.task import Task
from datetime import datetime
import re


def get_users():
    users = User.query.options(selectinload(User.tasks)).all()
    result = []
    for u in users:
        user_data = {
            "id": u.id,
            "name": u.name,
            "email": u.email,
            "role": u.role,
            "active": u.active,
            "created_at": str(u.created_at),
            "task_count": len(u.tasks),
        }
        result.append(user_data)
    return jsonify(result), 200


def get_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({"error": "Usuário não encontrado"}), 404

    data = user.to_dict()

    tasks = Task.query.filter_by(user_id=user_id).all()
    data["tasks"] = []
    for t in tasks:
        data["tasks"].append(t.to_dict())

    return jsonify(data), 200


def create_user():
    data = request.get_json()

    if not data:
        return jsonify({"error": "Dados inválidos"}), 400

    name = data.get("name")
    email = data.get("email")
    password = data.get("password")
    role = data.get("role", "user")

    if not name:
        return jsonify({"error": "Nome é obrigatório"}), 400
    if not email:
        return jsonify({"error": "Email é obrigatório"}), 400
    if not password:
        return jsonify({"error": "Senha é obrigatória"}), 400

    if not re.match(r"^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$", email):
        return jsonify({"error": "Email inválido"}), 400

    if len(password) < 4:
        return jsonify({"error": "Senha deve ter no mínimo 4 caracteres"}), 400

    existing = User.query.filter_by(email=email).first()
    if existing:
        return jsonify({"error": "Email já cadastrado"}), 409

    if role not in ["user", "admin", "manager"]:
        return jsonify({"error": "Role inválido"}), 400

    user = User()
    user.name = name
    user.email = email
    user.set_password(password)
    user.role = role

    try:
        db.session.add(user)
        db.session.commit()

        response_data = user.to_dict()
        return jsonify(response_data), 201
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Erro ao criar usuário"}), 500


def update_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({"error": "Usuário não encontrado"}), 404

    data = request.get_json()
    if not data:
        return jsonify({"error": "Dados inválidos"}), 400

    if "name" in data:
        user.name = data["name"]

    if "email" in data:
        if not re.match(r"^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$", data["email"]):
            return jsonify({"error": "Email inválido"}), 400

        existing = User.query.filter_by(email=data["email"]).first()
        if existing and existing.id != user_id:
            return jsonify({"error": "Email já cadastrado"}), 409
        user.email = data["email"]

    if "password" in data:
        if len(data["password"]) < 4:
            return jsonify({"error": "Senha muito curta"}), 400
        user.set_password(data["password"])

    if "role" in data:
        if data["role"] not in ["user", "admin", "manager"]:
            return jsonify({"error": "Role inválido"}), 400
        user.role = data["role"]

    if "active" in data:
        user.active = data["active"]

    try:
        db.session.commit()
        return jsonify(user.to_dict()), 200
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Erro ao atualizar"}), 500


def delete_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({"error": "Usuário não encontrado"}), 404

    tasks = Task.query.filter_by(user_id=user_id).all()
    for t in tasks:
        db.session.delete(t)

    try:
        db.session.delete(user)
        db.session.commit()
        return jsonify({"message": "Usuário deletado com sucesso"}), 200
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Erro ao deletar"}), 500


def get_user_tasks(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({"error": "Usuário não encontrado"}), 404

    tasks = Task.query.filter_by(user_id=user_id).all()
    result = []
    for t in tasks:
        task_data = {}
        task_data["id"] = t.id
        task_data["title"] = t.title
        task_data["description"] = t.description
        task_data["status"] = t.status
        task_data["priority"] = t.priority
        task_data["created_at"] = str(t.created_at)
        task_data["due_date"] = str(t.due_date) if t.due_date else None

        if t.due_date:
            if t.due_date < datetime.utcnow():
                if t.status != "done" and t.status != "cancelled":
                    task_data["overdue"] = True
                else:
                    task_data["overdue"] = False
            else:
                task_data["overdue"] = False
        else:
            task_data["overdue"] = False
        result.append(task_data)

    return jsonify(result), 200


def login():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Dados inválidos"}), 400

    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"error": "Email e senha são obrigatórios"}), 400

    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({"error": "Credenciais inválidas"}), 401

    if not user.check_password(password):
        return jsonify({"error": "Credenciais inválidas"}), 401

    if not user.active:
        return jsonify({"error": "Usuário inativo"}), 403

    if len(user.password) == 32:
        user.set_password(password)
        db.session.commit()

    return (
        jsonify(
            {
                "message": "Login realizado com sucesso",
                "user": user.to_dict(),
                "token": URLSafeTimedSerializer(current_app.secret_key).dumps(user.id),
            }
        ),
        200,
    )
