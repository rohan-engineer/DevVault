from flask import Blueprint, jsonify
from database.connection import get_db
from services.task_service import get_project_task_statistics

dashboard_bp = Blueprint("dashboard_bp", __name__, url_prefix="/api/dashboard")


@dashboard_bp.route("/stats", methods=["GET"])
def get_dashboard_stats():
    """
    GET /api/dashboard/stats
    Returns aggregated system statistics:
    - total_projects, active_projects, completed_projects
    - total_members
    - total_tasks, pending_tasks, completed_tasks
    - project_task_stats (computed from MongoDB aggregation pipeline)
    """
    try:
        db = get_db()

        # Project counts
        total_projects = db.projects.count_documents({})
        completed_projects = db.projects.count_documents({"status": "Completed"})
        active_projects = db.projects.count_documents({"status": {"$in": ["Planning", "In Progress"]}})

        # Member counts
        total_members = db.members.count_documents({})

        # Task counts
        total_tasks = db.tasks.count_documents({})
        completed_tasks = db.tasks.count_documents({"status": "Completed"})
        pending_tasks = db.tasks.count_documents({"status": {"$in": ["To Do", "In Progress"]}})

        # Aggregation pipeline per-project task breakdown
        project_task_stats = get_project_task_statistics()

        return jsonify({
            "success": True,
            "data": {
                "projects": {
                    "total": total_projects,
                    "active": active_projects,
                    "completed": completed_projects,
                },
                "members": {
                    "total": total_members,
                },
                "tasks": {
                    "total": total_tasks,
                    "pending": pending_tasks,
                    "completed": completed_tasks,
                },
                "project_task_breakdown": project_task_stats,
            }
        }), 200
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500
