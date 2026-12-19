from flask import Blueprint
from controllers import task as actions

task_bp = Blueprint("tasks", __name__)

task_bp.add_url_rule("/tasks", view_func=actions.get_tasks, methods=["GET"])
task_bp.add_url_rule(
    "/tasks/<int:task_id>", view_func=actions.get_task, methods=["GET"]
)
task_bp.add_url_rule("/tasks", view_func=actions.create_task, methods=["POST"])
task_bp.add_url_rule(
    "/tasks/<int:task_id>", view_func=actions.update_task, methods=["PUT"]
)
task_bp.add_url_rule(
    "/tasks/<int:task_id>", view_func=actions.delete_task, methods=["DELETE"]
)
task_bp.add_url_rule("/tasks/search", view_func=actions.search_tasks, methods=["GET"])
task_bp.add_url_rule("/tasks/stats", view_func=actions.task_stats, methods=["GET"])
