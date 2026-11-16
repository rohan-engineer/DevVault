from flask import Blueprint, request, jsonify
from database.connection import is_valid_object_id
from services.project_service import (
    create_project,
    get_all_projects,
    get_project_by_id,
    update_project,
    delete_project,
)

project_bp = Blueprint("project_bp", __name__, url_prefix="/api/projects")


@project_bp.route("", methods=["GET"])
def list_projects():
    """
    GET /api/projects
    Query parameters:
    - search: string (matches project_name)
    - status: string (Planning, In Progress, Completed)
    - page: integer (default 1)
    - limit: integer (default 10)
    """
    search = request.args.get("search", "")
    status = request.args.get("status", "")
    page = request.args.get("page", 1)
    limit = request.args.get("limit", 10)

    try:
        result = get_all_projects(search=search, status=status, page=page, limit=limit)
        return jsonify({
            "success": True,
            "data": result["projects"],
            "pagination": result["pagination"]
        }), 200
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@project_bp.route("/<project_id>", methods=["GET"])
def get_single_project(project_id):
    """GET /api/projects/<id>"""
    if not is_valid_object_id(project_id):
        return jsonify({"success": False, "error": "Invalid project ID format."}), 400

    try:
        project = get_project_by_id(project_id)
        if not project:
            return jsonify({"success": False, "error": f"Project with ID '{project_id}' not found."}), 404

        return jsonify({"success": True, "data": project}), 200
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@project_bp.route("", methods=["POST"])
def create_new_project():
    """POST /api/projects"""
    if not request.is_json:
        return jsonify({"success": False, "error": "Request body must be valid JSON."}), 400

    data = request.get_json() or {}
    try:
        new_project = create_project(data)
        return jsonify({
            "success": True,
            "message": "Project created successfully.",
            "data": new_project
        }), 201
    except ValueError as val_err:
        return jsonify({"success": False, "error": str(val_err)}), 400
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@project_bp.route("/<project_id>", methods=["PUT"])
def update_single_project(project_id):
    """PUT /api/projects/<id>"""
    if not is_valid_object_id(project_id):
        return jsonify({"success": False, "error": "Invalid project ID format."}), 400

    if not request.is_json:
        return jsonify({"success": False, "error": "Request body must be valid JSON."}), 400

    data = request.get_json() or {}
    try:
        updated = update_project(project_id, data)
        if not updated:
            return jsonify({"success": False, "error": f"Project with ID '{project_id}' not found."}), 404

        return jsonify({
            "success": True,
            "message": "Project updated successfully.",
            "data": updated
        }), 200
    except ValueError as val_err:
        return jsonify({"success": False, "error": str(val_err)}), 400
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@project_bp.route("/<project_id>", methods=["DELETE"])
def delete_single_project(project_id):
    """DELETE /api/projects/<id>"""
    if not is_valid_object_id(project_id):
        return jsonify({"success": False, "error": "Invalid project ID format."}), 400

    try:
        success = delete_project(project_id)
        if not success:
            return jsonify({"success": False, "error": f"Project with ID '{project_id}' not found."}), 404

        return jsonify({"success": True, "message": "Project deleted successfully."}), 200
    except ValueError as val_err:
        return jsonify({"success": False, "error": str(val_err)}), 400
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500
