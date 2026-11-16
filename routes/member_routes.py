from flask import Blueprint, request, jsonify
from database.connection import is_valid_object_id
from services.member_service import (
    create_member,
    get_all_members,
    get_member_by_id,
    update_member,
    delete_member,
    assign_member_to_project,
)

member_bp = Blueprint("member_bp", __name__, url_prefix="/api/members")


@member_bp.route("", methods=["GET"])
def list_members():
    """
    GET /api/members
    Query parameters:
    - search: string (matches member name)
    - page: integer (default 1)
    - limit: integer (default 10)
    """
    search = request.args.get("search", "")
    page = request.args.get("page", 1)
    limit = request.args.get("limit", 10)

    try:
        result = get_all_members(search=search, page=page, limit=limit)
        return jsonify({
            "success": True,
            "data": result["members"],
            "pagination": result["pagination"]
        }), 200
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@member_bp.route("/<member_id>", methods=["GET"])
def get_single_member(member_id):
    """GET /api/members/<id>"""
    if not is_valid_object_id(member_id):
        return jsonify({"success": False, "error": "Invalid member ID format."}), 400

    try:
        member = get_member_by_id(member_id)
        if not member:
            return jsonify({"success": False, "error": f"Member with ID '{member_id}' not found."}), 404

        return jsonify({"success": True, "data": member}), 200
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@member_bp.route("", methods=["POST"])
def create_new_member():
    """POST /api/members"""
    if not request.is_json:
        return jsonify({"success": False, "error": "Request body must be valid JSON."}), 400

    data = request.get_json() or {}
    try:
        new_member = create_member(data)
        return jsonify({
            "success": True,
            "message": "Team member created successfully.",
            "data": new_member
        }), 201
    except ValueError as val_err:
        return jsonify({"success": False, "error": str(val_err)}), 400
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@member_bp.route("/<member_id>", methods=["PUT"])
def update_single_member(member_id):
    """PUT /api/members/<id>"""
    if not is_valid_object_id(member_id):
        return jsonify({"success": False, "error": "Invalid member ID format."}), 400

    if not request.is_json:
        return jsonify({"success": False, "error": "Request body must be valid JSON."}), 400

    data = request.get_json() or {}
    try:
        updated = update_member(member_id, data)
        if not updated:
            return jsonify({"success": False, "error": f"Member with ID '{member_id}' not found."}), 404

        return jsonify({
            "success": True,
            "message": "Team member updated successfully.",
            "data": updated
        }), 200
    except ValueError as val_err:
        return jsonify({"success": False, "error": str(val_err)}), 400
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@member_bp.route("/<member_id>", methods=["DELETE"])
def delete_single_member(member_id):
    """DELETE /api/members/<id>"""
    if not is_valid_object_id(member_id):
        return jsonify({"success": False, "error": "Invalid member ID format."}), 400

    try:
        success = delete_member(member_id)
        if not success:
            return jsonify({"success": False, "error": f"Member with ID '{member_id}' not found."}), 404

        return jsonify({"success": True, "message": "Team member deleted successfully."}), 200
    except ValueError as val_err:
        return jsonify({"success": False, "error": str(val_err)}), 400
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@member_bp.route("/<member_id>/assign-project", methods=["POST"])
def assign_project(member_id):
    """POST /api/members/<id>/assign-project with {project_id: "..."}"""
    if not is_valid_object_id(member_id):
        return jsonify({"success": False, "error": "Invalid member ID format."}), 400

    data = request.get_json() or {}
    project_id = data.get("project_id")
    if not project_id:
        return jsonify({"success": False, "error": "project_id is required."}), 400

    try:
        updated = assign_member_to_project(member_id, project_id)
        return jsonify({
            "success": True,
            "message": "Project assigned to member successfully.",
            "data": updated
        }), 200
    except ValueError as val_err:
        return jsonify({"success": False, "error": str(val_err)}), 400
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500
