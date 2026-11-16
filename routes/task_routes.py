from flask import Blueprint, request, jsonify
from database.connection import is_valid_object_id
from services.task_service import (
    create_task,
    get_all_tasks,
    get_task_by_id,
    update_task,
    delete_task,
)

task_bp = Blueprint("task_bp", __name__, url_prefix="/api/tasks")


@task_bp.route("", methods=["GET"])
def list_tasks():
    """
    GET /api/tasks
    Query parameters:
    - project_id: filter by project
    - member_id: filter by assigned member
    - status: filter by status (To Do, In Progress, Completed)
    - priority: filter by priority (Low, Medium, High)
    - search: string (matches title)
    - page: integer (default 1)
    - limit: integer (default 10)
    """
    project_id = request.args.get("project_id", "")
    member_id = request.args.get("member_id", "")
    status = request.args.get("status", "")
    priority = request.args.get("priority", "")
    search = request.args.get("search", "")
    page = request.args.get("page", 1)
    limit = request.args.get("limit", 10)

    try:
        result = get_all_tasks(
            project_id=project_id,
            member_id=member_id,
            status=status,
            priority=priority,
            search=search,
            page=page,
            limit=limit,
        )
        return jsonify({
            "success": True,
            "data": result["tasks"],
            "pagination": result["pagination"]
        }), 200
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@task_bp.route("/<task_id>", methods=["GET"])
def get_single_task(task_id):
    """GET /api/tasks/<id>"""
    if not is_valid_object_id(task_id):
        return jsonify({"success": False, "error": "Invalid task ID format."}), 400

    try:
        task = get_task_by_id(task_id)
        if not task:
            return jsonify({"success": False, "error": f"Task with ID '{task_id}' not found."}), 404

        return jsonify({"success": True, "data": task}), 200
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@task_bp.route("", methods=["POST"])
def create_new_task():
    """POST /api/tasks"""
    if not request.is_json:
        return jsonify({"success": False, "error": "Request body must be valid JSON."}), 400

    data = request.get_json() or {}
    try:
        new_task = create_task(data)
        return jsonify({
            "success": True,
            "message": "Task created successfully.",
            "data": new_task
        }), 201
    except ValueError as val_err:
        return jsonify({"success": False, "error": str(val_err)}), 400
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@task_bp.route("/<task_id>", methods=["PUT"])
def update_single_task(task_id):
    """PUT /api/tasks/<id>"""
    if not is_valid_object_id(task_id):
        return jsonify({"success": False, "error": "Invalid task ID format."}), 400

    if not request.is_json:
        return jsonify({"success": False, "error": "Request body must be valid JSON."}), 400

    data = request.get_json() or {}
    try:
        updated = update_task(task_id, data)
        if not updated:
            return jsonify({"success": False, "error": f"Task with ID '{task_id}' not found."}), 404

        return jsonify({
            "success": True,
            "message": "Task updated successfully.",
            "data": updated
        }), 200
    except ValueError as val_err:
        return jsonify({"success": False, "error": str(val_err)}), 400
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@task_bp.route("/<task_id>", methods=["DELETE"])
def delete_single_task(task_id):
    """DELETE /api/tasks/<id>"""
    if not is_valid_object_id(task_id):
        return jsonify({"success": False, "error": "Invalid task ID format."}), 400

    try:
        success = delete_task(task_id)
        if not success:
            return jsonify({"success": False, "error": f"Task with ID '{task_id}' not found."}), 404

        return jsonify({"success": True, "message": "Task deleted successfully."}), 200
    except ValueError as val_err:
        return jsonify({"success": False, "error": str(val_err)}), 400
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500
