from datetime import datetime, timezone
import re
from bson import ObjectId
from database.connection import get_db, is_valid_object_id, to_object_id, serialize_doc

VALID_TASK_STATUSES = ["To Do", "In Progress", "Completed"]
VALID_TASK_PRIORITIES = ["Low", "Medium", "High"]


def create_task(data):
    """
    Create a new task.
    Validates required fields, enum values, and references to existing project and member.
    """
    db = get_db()

    title = data.get("title", "").strip() if isinstance(data.get("title"), str) else ""
    if not title:
        raise ValueError("Task title is required.")

    # Project reference is required
    project_id = str(data.get("project_id", "")).strip()
    if not project_id or not is_valid_object_id(project_id):
        raise ValueError("A valid project ID is required.")

    # Verify project exists in database
    project = db.projects.find_one({"_id": to_object_id(project_id)})
    if not project:
        raise ValueError(f"Referenced project with ID '{project_id}' does not exist.")

    # Member reference is optional, but if provided must be valid and exist
    assigned_member_id = data.get("assigned_member_id")
    if assigned_member_id:
        assigned_member_id = str(assigned_member_id).strip()
        if not is_valid_object_id(assigned_member_id):
            raise ValueError("Invalid assigned member ID format.")
        member = db.members.find_one({"_id": to_object_id(assigned_member_id)})
        if not member:
            raise ValueError(f"Referenced team member with ID '{assigned_member_id}' does not exist.")
    else:
        assigned_member_id = None

    status = data.get("status", "To Do")
    if status not in VALID_TASK_STATUSES:
        raise ValueError(f"Invalid status '{status}'. Allowed statuses: {', '.join(VALID_TASK_STATUSES)}")

    priority = data.get("priority", "Medium")
    if priority not in VALID_TASK_PRIORITIES:
        raise ValueError(f"Invalid priority '{priority}'. Allowed priorities: {', '.join(VALID_TASK_PRIORITIES)}")

    description = data.get("description", "").strip() if isinstance(data.get("description"), str) else ""
    due_date = data.get("due_date") or None

    doc = {
        "title": title,
        "description": description,
        "project_id": str(project_id),
        "assigned_member_id": str(assigned_member_id) if assigned_member_id else None,
        "priority": priority,
        "status": status,
        "due_date": due_date,
        "created_at": datetime.now(timezone.utc),
    }

    result = db.tasks.insert_one(doc)
    doc["_id"] = result.inserted_id

    # If assigned to a member, also link project to that member if not already present
    if assigned_member_id:
        db.members.update_one(
            {"_id": to_object_id(assigned_member_id)},
            {"$addToSet": {"assigned_projects": str(project_id)}}
        )

    return _enrich_task(doc)


def _enrich_task(doc):
    """Attach project_name and member_name to the serialized task for easy display."""
    task = serialize_doc(doc, id_field="task_id")
    if not task:
        return None

    db = get_db()
    # Attach project details
    if task.get("project_id") and is_valid_object_id(task["project_id"]):
        proj = db.projects.find_one({"_id": to_object_id(task["project_id"])})
        task["project_name"] = proj.get("project_name") if proj else "Unknown Project"
    else:
        task["project_name"] = "Unknown Project"

    # Attach member details
    if task.get("assigned_member_id") and is_valid_object_id(task["assigned_member_id"]):
        mem = db.members.find_one({"_id": to_object_id(task["assigned_member_id"])})
        task["assigned_member_name"] = mem.get("name") if mem else "Unknown Member"
    else:
        task["assigned_member_name"] = "Unassigned"

    return task


def get_all_tasks(project_id=None, member_id=None, status=None, priority=None, search=None, page=1, limit=10):
    """
    Retrieve tasks with filtering by project, member, status, priority, and text search.
    Implements pagination.
    """
    db = get_db()
    query = {}

    if project_id and project_id.strip():
        pid = project_id.strip()
        # Support string or ObjectId matching
        if is_valid_object_id(pid):
            query["$or"] = [{"project_id": pid}, {"project_id": to_object_id(pid)}]
        else:
            query["project_id"] = pid

    if member_id and member_id.strip():
        mid = member_id.strip()
        if is_valid_object_id(mid):
            member_filter = [{"assigned_member_id": mid}, {"assigned_member_id": to_object_id(mid)}]
            if "$or" in query:
                query["$and"] = [{"$or": query.pop("$or")}, {"$or": member_filter}]
            else:
                query["$or"] = member_filter
        else:
            query["assigned_member_id"] = mid

    if status and status.strip():
        query["status"] = status.strip()

    if priority and priority.strip():
        query["priority"] = priority.strip()

    if search and search.strip():
        safe_search = re.escape(search.strip())
        query["title"] = {"$regex": safe_search, "$options": "i"}

    try:
        page = max(1, int(page))
        limit = max(1, min(100, int(limit)))
    except (ValueError, TypeError):
        page = 1
        limit = 10

    skip = (page - 1) * limit
    total_count = db.tasks.count_documents(query)
    total_pages = max(1, (total_count + limit - 1) // limit) if total_count > 0 else 1

    cursor = db.tasks.find(query).sort("created_at", -1).skip(skip).limit(limit)
    tasks = [_enrich_task(doc) for doc in cursor]

    return {
        "tasks": tasks,
        "pagination": {
            "page": page,
            "limit": limit,
            "total": total_count,
            "total_pages": total_pages,
            "has_next": page < total_pages,
            "has_prev": page > 1,
        },
    }


def get_task_by_id(task_id):
    """Retrieve an individual task by ID."""
    if not is_valid_object_id(task_id):
        return None

    db = get_db()
    doc = db.tasks.find_one({"_id": to_object_id(task_id)})
    return _enrich_task(doc) if doc else None


def update_task(task_id, data):
    """
    Update task details.
    Validates status, priority, and project/member references if modified.
    """
    if not is_valid_object_id(task_id):
        raise ValueError("Invalid task ID format.")

    db = get_db()
    obj_id = to_object_id(task_id)
    existing = db.tasks.find_one({"_id": obj_id})
    if not existing:
        return None

    updates = {}

    if "title" in data:
        title = data["title"].strip() if isinstance(data["title"], str) else ""
        if not title:
            raise ValueError("Task title cannot be empty.")
        updates["title"] = title

    if "status" in data:
        status = data["status"]
        if status not in VALID_TASK_STATUSES:
            raise ValueError(f"Invalid status '{status}'. Allowed statuses: {', '.join(VALID_TASK_STATUSES)}")
        updates["status"] = status

    if "priority" in data:
        priority = data["priority"]
        if priority not in VALID_TASK_PRIORITIES:
            raise ValueError(f"Invalid priority '{priority}'. Allowed priorities: {', '.join(VALID_TASK_PRIORITIES)}")
        updates["priority"] = priority

    if "description" in data:
        updates["description"] = data["description"].strip() if isinstance(data["description"], str) else ""

    if "due_date" in data:
        updates["due_date"] = data["due_date"] or None

    if "project_id" in data:
        pid = str(data["project_id"]).strip()
        if not pid or not is_valid_object_id(pid):
            raise ValueError("Invalid project ID format.")
        project = db.projects.find_one({"_id": to_object_id(pid)})
        if not project:
            raise ValueError(f"Referenced project with ID '{pid}' does not exist.")
        updates["project_id"] = str(pid)

    if "assigned_member_id" in data:
        mid = data["assigned_member_id"]
        if mid:
            mid = str(mid).strip()
            if not is_valid_object_id(mid):
                raise ValueError("Invalid assigned member ID format.")
            member = db.members.find_one({"_id": to_object_id(mid)})
            if not member:
                raise ValueError(f"Referenced team member with ID '{mid}' does not exist.")
            updates["assigned_member_id"] = str(mid)
        else:
            updates["assigned_member_id"] = None

    if updates:
        db.tasks.update_one({"_id": obj_id}, {"$set": updates})

    updated = db.tasks.find_one({"_id": obj_id})
    return _enrich_task(updated)


def delete_task(task_id):
    """Delete a task by ID."""
    if not is_valid_object_id(task_id):
        raise ValueError("Invalid task ID format.")

    db = get_db()
    obj_id = to_object_id(task_id)
    res = db.tasks.delete_one({"_id": obj_id})
    return res.deleted_count > 0


def get_project_task_statistics():
    """
    Execute a MongoDB aggregation pipeline to compute task metrics per project:
    - Total tasks per project
    - Completed tasks per project
    - Pending tasks per project (To Do + In Progress)
    Also enriches with project name and handles projects with 0 tasks.
    """
    db = get_db()

    pipeline = [
        {
            "$group": {
                "_id": "$project_id",
                "total_tasks": {"$sum": 1},
                "completed_tasks": {
                    "$sum": {
                        "$cond": [{"$eq": ["$status", "Completed"]}, 1, 0]
                    }
                },
                "pending_tasks": {
                    "$sum": {
                        "$cond": [{"$ne": ["$status", "Completed"]}, 1, 0]
                    }
                },
            }
        }
    ]

    agg_results = list(db.tasks.aggregate(pipeline))
    agg_map = {}
    for item in agg_results:
        pid = str(item["_id"]) if item["_id"] else "unassigned"
        agg_map[pid] = {
            "total_tasks": item.get("total_tasks", 0),
            "completed_tasks": item.get("completed_tasks", 0),
            "pending_tasks": item.get("pending_tasks", 0),
        }

    # Fetch all projects to provide complete stats including projects with 0 tasks
    all_projects = list(db.projects.find().sort("created_at", -1))
    project_stats = []

    for proj in all_projects:
        pid_str = str(proj["_id"])
        stats = agg_map.get(pid_str, {"total_tasks": 0, "completed_tasks": 0, "pending_tasks": 0})
        completion_pct = round((stats["completed_tasks"] / stats["total_tasks"] * 100), 1) if stats["total_tasks"] > 0 else 0.0

        project_stats.append({
            "project_id": pid_str,
            "project_name": proj.get("project_name", "Untitled Project"),
            "status": proj.get("status", "Planning"),
            "total_tasks": stats["total_tasks"],
            "completed_tasks": stats["completed_tasks"],
            "pending_tasks": stats["pending_tasks"],
            "completion_percentage": completion_pct,
        })

    return project_stats
