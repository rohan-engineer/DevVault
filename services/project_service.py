from datetime import datetime, timezone
import re
from bson import ObjectId
from database.connection import get_db, is_valid_object_id, to_object_id, serialize_doc

VALID_PROJECT_STATUSES = ["Planning", "In Progress", "Completed"]


def _format_tech_stack(tech_stack):
    """Normalize tech stack into a clean list of trimmed strings."""
    if isinstance(tech_stack, list):
        return [str(t).strip() for t in tech_stack if str(t).strip()]
    if isinstance(tech_stack, str):
        return [t.strip() for t in tech_stack.split(",") if t.strip()]
    return []


def create_project(data):
    """
    Create a new project.
    Validates required fields and status enum.
    """
    db = get_db()

    project_name = data.get("project_name", "").strip() if isinstance(data.get("project_name"), str) else ""
    if not project_name:
        raise ValueError("Project name is required.")

    status = data.get("status", "Planning")
    if status not in VALID_PROJECT_STATUSES:
        raise ValueError(f"Invalid status '{status}'. Allowed statuses: {', '.join(VALID_PROJECT_STATUSES)}")

    description = data.get("description", "").strip() if isinstance(data.get("description"), str) else ""
    technology_stack = _format_tech_stack(data.get("technology_stack", []))
    start_date = data.get("start_date") or None
    deadline = data.get("deadline") or None

    doc = {
        "project_name": project_name,
        "description": description,
        "technology_stack": technology_stack,
        "status": status,
        "start_date": start_date,
        "deadline": deadline,
        "created_at": datetime.now(timezone.utc),
    }

    result = db.projects.insert_one(doc)
    doc["_id"] = result.inserted_id
    return serialize_doc(doc, id_field="project_id")


def get_all_projects(search=None, status=None, page=1, limit=10):
    """
    Retrieve projects with optional search by project_name, status filter, and pagination.
    Uses MongoDB query filtering and avoids loading all documents.
    """
    db = get_db()
    query = {}

    if search and search.strip():
        # Case-insensitive substring match using regex
        safe_search = re.escape(search.strip())
        query["project_name"] = {"$regex": safe_search, "$options": "i"}

    if status and status.strip():
        query["status"] = status.strip()

    try:
        page = max(1, int(page))
        limit = max(1, min(100, int(limit)))
    except (ValueError, TypeError):
        page = 1
        limit = 10

    skip = (page - 1) * limit
    total_count = db.projects.count_documents(query)
    total_pages = max(1, (total_count + limit - 1) // limit) if total_count > 0 else 1

    cursor = db.projects.find(query).sort("created_at", -1).skip(skip).limit(limit)
    projects = [serialize_doc(doc, id_field="project_id") for doc in cursor]

    return {
        "projects": projects,
        "pagination": {
            "page": page,
            "limit": limit,
            "total": total_count,
            "total_pages": total_pages,
            "has_next": page < total_pages,
            "has_prev": page > 1,
        },
    }


def get_project_by_id(project_id):
    """Retrieve an individual project by ID."""
    if not is_valid_object_id(project_id):
        return None

    db = get_db()
    doc = db.projects.find_one({"_id": to_object_id(project_id)})
    return serialize_doc(doc, id_field="project_id") if doc else None


def update_project(project_id, data):
    """Update project details."""
    if not is_valid_object_id(project_id):
        raise ValueError("Invalid project ID format.")

    db = get_db()
    existing = db.projects.find_one({"_id": to_object_id(project_id)})
    if not existing:
        return None

    updates = {}

    if "project_name" in data:
        name = data["project_name"].strip() if isinstance(data["project_name"], str) else ""
        if not name:
            raise ValueError("Project name cannot be empty.")
        updates["project_name"] = name

    if "status" in data:
        status = data["status"]
        if status not in VALID_PROJECT_STATUSES:
            raise ValueError(f"Invalid status '{status}'. Allowed statuses: {', '.join(VALID_PROJECT_STATUSES)}")
        updates["status"] = status

    if "description" in data:
        updates["description"] = data["description"].strip() if isinstance(data["description"], str) else ""

    if "technology_stack" in data:
        updates["technology_stack"] = _format_tech_stack(data["technology_stack"])

    if "start_date" in data:
        updates["start_date"] = data["start_date"] or None

    if "deadline" in data:
        updates["deadline"] = data["deadline"] or None

    if updates:
        db.projects.update_one({"_id": to_object_id(project_id)}, {"$set": updates})

    updated_doc = db.projects.find_one({"_id": to_object_id(project_id)})
    return serialize_doc(updated_doc, id_field="project_id")


def delete_project(project_id):
    """
    Delete a project, associated tasks, and remove reference from team members.
    """
    if not is_valid_object_id(project_id):
        raise ValueError("Invalid project ID format.")

    db = get_db()
    obj_id = to_object_id(project_id)
    project = db.projects.find_one({"_id": obj_id})
    if not project:
        return False

    # Delete project
    db.projects.delete_one({"_id": obj_id})

    # Delete tasks linked to this project (or project_id as string/ObjectId)
    db.tasks.delete_many({
        "$or": [
            {"project_id": str(obj_id)},
            {"project_id": obj_id}
        ]
    })

    # Pull project from assigned_projects in members collection
    db.members.update_many(
        {"assigned_projects": {"$in": [str(obj_id), obj_id]}},
        {"$pull": {"assigned_projects": {"$in": [str(obj_id), obj_id]}}}
    )

    return True
