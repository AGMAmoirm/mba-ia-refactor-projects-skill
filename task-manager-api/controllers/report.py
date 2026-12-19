from sqlalchemy.exc import SQLAlchemyError
from flask import request, jsonify
from database import db
from sqlalchemy.orm import selectinload
from models.user import User
from models.category import Category


from services import reports


def summary_report():
    return jsonify(reports.summary_report()), 200


def user_report(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return jsonify(error="Usuário não encontrado"), 404
    return jsonify(reports.user_report(user)), 200


def get_categories():
    categories = Category.query.options(selectinload(Category.tasks)).all()
    result = []
    for c in categories:
        cat_data = c.to_dict()
        cat_data["task_count"] = len(c.tasks)
        result.append(cat_data)
    return jsonify(result), 200


def create_category():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Dados inválidos"}), 400

    name = data.get("name")
    if not name:
        return jsonify({"error": "Nome é obrigatório"}), 400

    category = Category()
    category.name = name
    category.description = data.get("description", "")
    category.color = data.get("color", "#000000")

    try:
        db.session.add(category)
        db.session.commit()
        return jsonify(category.to_dict()), 201
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Erro ao criar categoria"}), 500


def update_category(cat_id):
    cat = db.session.get(Category, cat_id)
    if not cat:
        return jsonify({"error": "Categoria não encontrada"}), 404

    data = request.get_json()
    if "name" in data:
        cat.name = data["name"]
    if "description" in data:
        cat.description = data["description"]
    if "color" in data:
        cat.color = data["color"]

    try:
        db.session.commit()
        return jsonify(cat.to_dict()), 200
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Erro ao atualizar"}), 500


def delete_category(cat_id):
    cat = db.session.get(Category, cat_id)
    if not cat:
        return jsonify({"error": "Categoria não encontrada"}), 404

    try:
        db.session.delete(cat)
        db.session.commit()
        return jsonify({"message": "Categoria deletada"}), 200
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Erro ao deletar"}), 500
