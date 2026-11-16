from datetime import datetime, timezone
import re
from bson import ObjectId
from database.connection import get_db, is_valid_object_id, to_object_id, serialize_doc

EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")


def _format_skills(skills):
    """Normalize skills into a clean list of trimmed strings."""
    if isinstance(skills, list):
        return [str(s).strip() for s in skills if str(s).strip()]
    if isinstance(skills, str):
        return [s.strip() for s in skills.split(",") if s.strip()]
    return []


def is_valid_email(email: str) -> bool:
    """Validate email format."""
    if not email or not isinstance(email, str):
        return False
    return bool(EMAIL_REGEX.match(email.strip()))


def create_member(data):
    """
    Create a new team member.
    Validates required fields, email format, and unique email.
    """
    db = get_db()

    name = data.get("name", "").strip() if isinstance(data.get("name"), str) else ""
    if not name:
        raise ValueError("Member name is required.")

    email = data.get("email", "").strip().lower() if isinstance(data.get("email"), str) else ""
    if not email:
        raise ValueError("Email address is required.")
    if not is_valid_email(email):
        raise ValueError("Please provide a valid email address.")

    # Check for existing member with same email
    existing = db.members.find_one({"email": email})
    if existing:
        raise ValueError(f"A team member with email '{email}' already exists.")

    role = data.get("role", "Developer").strip() if isinstance(data.get("role"), str) else "Developer"
    skills = _format_skills(data.get("skills", []))

    # Assigned projects (ensure strings)
    assigned_projects = []
    raw_projects = data.get("assigned_projects", [])
    if isinstance(raw_projects, list):
        for p in raw_projects:
            pid = str(p).strip()
            if pid and is_valid_object_id(pid):
                # Verify project exists
                if db.projects.find_one({"_id": to_object_id(pid)}):
                    assigned_projects.append(pid)

    doc = {
        "name": name,
        "email": email,
        "role": role,
        "skills": skills,
        "assigned_projects": assigned_projects,
        "created_at": datetime.now(timezone.utc),
    }

    result = db.members.insert_one(doc)
    doc["_id"] = result.inserted_id
    return serialize_doc(doc, id_field="member_id")


def get_all_members(search=None, page=1, limit=10):
    """
    Retrieve team members with optional search by name and pagination.
    Avoids loading all documents at once.
    """
    db = get_db()
    query = {}

    if search and search.strip():
        safe_search = re.escape(search.strip())
        query["name"] = {"$regex": safe_search, "$options": "i"}

    try:
        page = max(1, int(page))
        limit = max(1, min(100, int(limit)))
    except (ValueError, TypeError):
        page = 1
        limit = 10

    skip = (page - 1) * limit
    total_count = db.members.count_documents(query)
    total_pages = max(1, (total_count + limit - 1) // limit) if total_count > 0 else 1

    cursor = db.members.find(query).sort("created_at", -1).skip(skip).limit(limit)
    members = [serialize_doc(doc, id_field="member_id") for doc in cursor]

    return {
        "members": members,
        "pagination": {
            "page": page,
            "limit": limit,
            "total": total_count,
            "total_pages": total_pages,
            "has_next": page < total_pages,
            "has_prev": page > 1,
        },
    }


def get_member_by_id(member_id):
    """Retrieve an individual team member by ID."""
    if not is_valid_object_id(member_id):
        return None

    db = get_db()
    doc = db.members.find_one({"_id": to_object_id(member_id)})
    return serialize_doc(doc, id_field="member_id") if doc else None


def update_member(member_id, data):
    """Update team member details."""
    if not is_valid_object_id(member_id):
        raise ValueError("Invalid member ID format.")

    db = get_db()
    obj_id = to_object_id(member_id)
    existing = db.members.find_one({"_id": obj_id})
    if not existing:
        return None

    updates = {}

    if "name" in data:
        name = data["name"].strip() if isinstance(data["name"], str) else ""
        if not name:
            raise ValueError("Member name cannot be empty.")
        updates["name"] = name

    if "email" in data:
        email = data["email"].strip().lower() if isinstance(data["email"], str) else ""
        if not email or not is_valid_email(email):
            raise ValueError("Please provide a valid email address.")
        # Check uniqueness if email is changed
        duplicate = db.members.find_one({"email": email, "_id": {"$ne": obj_id}})
        if duplicate:
            raise ValueError(f"Email '{email}' is already in use by another member.")
        updates["email"] = email

    if "role" in data:
        role = data["role"].strip() if isinstance(data["role"], str) else ""
        if not role:
            raise ValueError("Role cannot be empty.")
        updates["role"] = role

    if "skills" in data:
        updates["skills"] = _format_skills(data["skills"])

    if "assigned_projects" in data:
        raw_projects = data["assigned_projects"]
        valid_projects = []
        if isinstance(raw_projects, list):
            for p in raw_projects:
                pid = str(p).strip()
                if pid and is_valid_object_id(pid):
                    if db.projects.find_one({"_id": to_object_id(pid)}):
                        valid_projects.append(pid)
        updates["assigned_projects"] = valid_projects

    if updates:
        db.members.update_one({"_id": obj_id}, {"$set": updates})

    updated = db.members.find_one({"_id": obj_id})
    return serialize_doc(updated, id_field="member_id")


def assign_member_to_project(member_id, project_id):
    """Assign a member to a project."""
    if not is_valid_object_id(member_id):
        raise ValueError("Invalid member ID format.")
    if not is_valid_object_id(project_id):
        raise ValueError("Invalid project ID format.")

    db = get_db()
    member = db.members.find_one({"_id": to_object_id(member_id)})
    if not member:
        raise ValueError("Team member not found.")

    project = db.projects.find_one({"_id": to_object_id(project_id)})
    if not project:
        raise ValueError("Project not found.")

    str_pid = str(project_id)
    db.members.update_one(
        {"_id": to_object_id(member_id)},
        {"$addToSet": {"assigned_projects": str_pid}}
    )

    updated = db.members.find_one({"_id": to_object_id(member_id)})
    return serialize_doc(updated, id_field="member_id")


def delete_member(member_id):
    """
    Delete a team member and unassign them from any linked tasks.
    """
    if not is_valid_object_id(member_id):
        raise ValueError("Invalid member ID format.")

    db = get_db()
    obj_id = to_object_id(member_id)
    member = db.members.find_one({"_id": obj_id})
    if not member:
        return False

    db.members.delete_one({"_id": obj_id})

    # Unassign this member from tasks
    db.tasks.update_many(
        {"$or": [{"assigned_member_id": str(obj_id)}, {"assigned_member_id": obj_id}]},
        {"$set": {"assigned_member_id": None}}
    )

    return True
