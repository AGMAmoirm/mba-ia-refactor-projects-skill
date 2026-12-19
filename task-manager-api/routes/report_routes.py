from flask import Blueprint
from controllers import report as actions

report_bp = Blueprint("reports", __name__)

report_bp.add_url_rule(
    "/reports/summary", view_func=actions.summary_report, methods=["GET"]
)
report_bp.add_url_rule(
    "/reports/user/<int:user_id>", view_func=actions.user_report, methods=["GET"]
)
report_bp.add_url_rule("/categories", view_func=actions.get_categories, methods=["GET"])
report_bp.add_url_rule(
    "/categories", view_func=actions.create_category, methods=["POST"]
)
report_bp.add_url_rule(
    "/categories/<int:cat_id>", view_func=actions.update_category, methods=["PUT"]
)
report_bp.add_url_rule(
    "/categories/<int:cat_id>", view_func=actions.delete_category, methods=["DELETE"]
)
