# DevVault – Developer Project Management API & Dashboard

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.x-lightgrey.svg)](https://flask.palletsprojects.com/)
[![MongoDB](https://img.shields.io/badge/MongoDB-Atlas%20%2F%20Local-green.svg)](https://www.mongodb.com/)
[![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-purple.svg)](https://getbootstrap.com/)
[![Tests](https://img.shields.io/badge/Tests-21%20Passed-brightgreen.svg)]()

![ML Lab Four Failure-Mode Experiments](ml-lab/ml_lab_overview.png)

### Highlights at a Glance
- **REST API & MongoDB Design:** Full CRUD for Projects, Members, and Tasks with aggregation pipelines, indexing, Postman collection, and **21/21 passing `pytest` tests**.
- **Issue Router & ML Lab (`ml-lab/`):** Five deterministic reliability experiments measuring 1-pixel vision shift recovery (`40.89% → 91.33%`), typo-tolerant search gating (`12 → 2` false hits), scheduling starvation aging (`1,637 → 187`), seasonal spike baselines (`5/20 → 18/20`), and discounted Thompson sampling (`-30%` regret).
- **[SplitScope](ml-lab/splitscope/)** · [Try the demo](https://splitscope-rohan.gauzyshell1.chatgpt.site) — Compare test accuracy on familiar versus unseen synthetic motors.
- **[Gridloom](ml-lab/gridloom/)** — Replay a synthetic demand shock, then compare forecast coverage and interval width across three history windows.
- **[ReviewBudget](ml-lab/reviewbudget/)** · [Try the demo](https://reviewbudget-rohan.gauzyshell1.chatgpt.site) — Compare three ways to allocate 160 review slots across 900 synthetic cases. Inspect precision, recall and selection rates by group.


**DevVault** is a full-featured, developer-centric project management REST API and modern interactive dashboard built with **Python**, **Flask**, and **MongoDB**. It showcases clean backend architecture, relational data modeling inside a document store, indexing for fast lookups, aggregation pipelines for real-time metrics, input validation, and an accessible frontend.

---

## 1. Project Overview & Features

DevVault manages software development workflows across three core interconnected entities:
- **Projects**: Track software initiatives, technology stacks, timelines, and statuses (`Planning`, `In Progress`, `Completed`).
- **Team Members**: Manage developers, skill inventories, email validation, and project allocations.
- **Tasks**: Assign actionable tickets to developers and projects with priority levels (`Low`, `Medium`, `High`) and statuses (`To Do`, `In Progress`, `Completed`).

### Key Highlights
- **Full CRUD Operations**: Create, read, update, and delete projects, members, and tasks.
- **Advanced Querying & Pagination**: Server-side filtering, regex-based search, sorting, and pagination across all list endpoints.
- **MongoDB Indexing**: Indexes on `project_name`, member `email` (unique), task `status`, and task `project_id`.
- **MongoDB Aggregation Pipeline**: Computes real-time project statistics (total tasks, completed tasks, pending tasks, completion percentage).
- **Relational Integrity**: Enforces valid MongoDB ObjectIds and checks referenced project and member existence before task creation.
- **Interactive UI**: Responsive Bootstrap 5 dashboard with modal forms, real-time metrics, and live API communication.
- **Zero-Friction Preview**: Built-in intelligent fallback to an in-memory mock MongoDB (`mongomock`) if local/Atlas MongoDB is unreachable during initial testing.

---

## 2. Technology Stack

- **Backend**: Python 3.11+, Flask 3.x, Flask-CORS, PyMongo, python-dotenv
- **Database**: MongoDB (MongoDB Atlas or Local MongoDB `mongod`)
- **Frontend**: HTML5, Vanilla JavaScript (ES6+), Bootstrap 5, Bootstrap Icons
- **Testing**: `pytest` (21 automated unit and integration tests)
- **API Client**: Postman (collection file included)

---

## 3. Project Architecture & Directory Structure

```
devvault/
│
├── app.py                      # Flask Application Factory & Server entry point
├── config.py                   # Environment configuration (Dev, Test, Prod)
├── requirements.txt            # Python dependencies
├── .env.example                # Sample environment variables
├── .env                        # Local environment configuration
├── README.md                   # Comprehensive documentation
├── devvault_postman_collection.json # Ready-to-import Postman collection
│
├── database/
│   ├── __init__.py
│   └── connection.py           # MongoDB connection manager, indexes, serializer
│
├── routes/
│   ├── __init__.py
│   ├── project_routes.py       # REST API endpoints for /api/projects
│   ├── member_routes.py        # REST API endpoints for /api/members
│   ├── task_routes.py          # REST API endpoints for /api/tasks
│   └── dashboard_routes.py     # Aggregation endpoints for /api/dashboard
│
├── services/
│   ├── __init__.py
│   ├── project_service.py      # Business logic & queries for Projects
│   ├── member_service.py       # Business logic & queries for Team Members
│   └── task_service.py         # Business logic, validation & Aggregations for Tasks
│
├── templates/
│   ├── index.html              # Dashboard overview page
│   ├── projects.html           # Projects management page
│   ├── members.html            # Team members page
│   └── tasks.html              # Task tracking page
│
├── static/
│   ├── css/
│   │   └── style.css           # Custom styling (white background, blue accent)
│   └── js/
│       ├── dashboard.js        # Dashboard real-time statistics fetcher
│       ├── projects.js         # Projects CRUD client script
│       ├── members.js          # Members CRUD client script
│       └── tasks.js            # Tasks CRUD & filter client script
│
└── tests/
    ├── conftest.py             # Pytest fixtures and isolated test database
    ├── test_projects.py        # Unit tests for project APIs
    ├── test_members.py         # Unit tests for member APIs
    └── test_tasks.py           # Unit tests for task APIs & aggregation
```

---

## 4. MongoDB Database Design

### Collections & Schemas

#### 1. `projects` Collection
```json
{
  "_id": ObjectId("665f1a2b3c4d5e6f7a8b9c01"),
  "project_name": "DevVault API",
  "description": "Developer project management REST API",
  "technology_stack": ["Python", "Flask", "MongoDB"],
  "status": "In Progress",
  "start_date": "2026-01-01",
  "deadline": "2026-06-30",
  "created_at": "2026-11-16T06:30:00Z"
}
```

#### 2. `members` Collection
```json
{
  "_id": ObjectId("665f1a2b3c4d5e6f7a8b9c02"),
  "name": "Jane Developer",
  "email": "jane@example.com",
  "role": "Senior Backend Engineer",
  "skills": ["Python", "Flask", "MongoDB", "Docker"],
  "assigned_projects": ["665f1a2b3c4d5e6f7a8b9c01"],
  "created_at": "2026-11-16T06:31:00Z"
}
```

#### 3. `tasks` Collection
```json
{
  "_id": ObjectId("665f1a2b3c4d5e6f7a8b9c03"),
  "title": "Design MongoDB Aggregation Pipeline",
  "description": "Calculate project completion rates",
  "project_id": "665f1a2b3c4d5e6f7a8b9c01",
  "assigned_member_id": "665f1a2b3c4d5e6f7a8b9c02",
  "priority": "High",
  "status": "In Progress",
  "due_date": "2026-04-15",
  "created_at": "2026-11-16T06:32:00Z"
}
```

### Indexes Created
| Collection | Field Indexed | Type | Purpose |
| :--- | :--- | :--- | :--- |
| `projects` | `project_name` | Ascending | Fast case-insensitive regex search |
| `members` | `email` | Unique Ascending | Prevents duplicate user accounts |
| `tasks` | `status` | Ascending | Speeds up dashboard and status queries |
| `tasks` | `project_id` | Ascending | Optimizes project task aggregations |

---

## 5. REST API Documentation

### Base URL: `http://localhost:5000`

### Projects Endpoints
| Method | Endpoint | Description | Query Parameters |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/projects` | List projects (paginated) | `search`, `status`, `page`, `limit` |
| `GET` | `/api/projects/<id>` | Get project by ID | - |
| `POST` | `/api/projects` | Create a new project | Request body (JSON) |
| `PUT` | `/api/projects/<id>` | Update project details | Request body (JSON) |
| `DELETE` | `/api/projects/<id>` | Delete project & cascade tasks | - |

#### Sample Project Payload (`POST /api/projects`)
```json
{
  "project_name": "DevVault API",
  "description": "Developer Project Management REST API",
  "technology_stack": ["Python", "Flask", "MongoDB"],
  "status": "In Progress",
  "start_date": "2026-01-01",
  "deadline": "2026-06-30"
}
```

---

### Team Members Endpoints
| Method | Endpoint | Description | Query Parameters |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/members` | List members (paginated) | `search`, `page`, `limit` |
| `GET` | `/api/members/<id>` | Get member by ID | - |
| `POST` | `/api/members` | Register new team member | Request body (JSON) |
| `PUT` | `/api/members/<id>` | Update member details | Request body (JSON) |
| `DELETE` | `/api/members/<id>` | Delete member & unassign tasks | - |
| `POST` | `/api/members/<id>/assign-project` | Assign member to a project | `{"project_id": "<id>"}` |

#### Sample Member Payload (`POST /api/members`)
```json
{
  "name": "Sarah Connor",
  "email": "sarah@example.com",
  "role": "Lead Architect",
  "skills": ["Python", "Flask", "Distributed Systems"],
  "assigned_projects": []
}
```

---

### Tasks Endpoints
| Method | Endpoint | Description | Query Parameters |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/tasks` | List tasks (filtered & paginated) | `project_id`, `member_id`, `status`, `priority`, `search`, `page`, `limit` |
| `GET` | `/api/tasks/<id>` | Get task by ID | - |
| `POST` | `/api/tasks` | Create task linked to project | Request body (JSON) |
| `PUT` | `/api/tasks/<id>` | Update task or progress status | Request body (JSON) |
| `DELETE` | `/api/tasks/<id>` | Delete task | - |

#### Sample Task Payload (`POST /api/tasks`)
```json
{
  "title": "Setup JWT Authentication",
  "description": "Add token generation and verification middleware",
  "project_id": "665f1a2b3c4d5e6f7a8b9c01",
  "assigned_member_id": "665f1a2b3c4d5e6f7a8b9c02",
  "priority": "High",
  "status": "To Do",
  "due_date": "2026-04-10"
}
```

---

### Dashboard Statistics Endpoint
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/dashboard/stats` | Aggregated metrics for projects, members, tasks, and per-project task breakdown |

#### Sample Response (`GET /api/dashboard/stats`)
```json
{
  "success": true,
  "data": {
    "projects": {
      "total": 3,
      "active": 2,
      "completed": 1
    },
    "members": {
      "total": 5
    },
    "tasks": {
      "total": 12,
      "pending": 8,
      "completed": 4
    },
    "project_task_breakdown": [
      {
        "project_id": "665f1a2b3c4d5e6f7a8b9c01",
        "project_name": "DevVault API",
        "status": "In Progress",
        "total_tasks": 6,
        "completed_tasks": 3,
        "pending_tasks": 3,
        "completion_percentage": 50.0
      }
    ]
  }
}
```

---

## 6. Installation & Quickstart

### Prerequisites
- Python 3.10+
- MongoDB installed locally OR a free MongoDB Atlas connection string

### Step 1: Clone or Navigate to Directory
```bash
cd devvault
```

### Step 2: Create and Activate Virtual Environment (Optional but Recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux / macOS
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
Edit `.env` to configure your MongoDB connection:
```ini
PORT=5000
FLASK_ENV=development
FLASK_DEBUG=True

# For Local MongoDB:
MONGO_URI=mongodb://localhost:27017/devvault
DB_NAME=devvault

# For MongoDB Atlas:
# MONGO_URI=mongodb+srv://<username>:<password>@cluster0.abcde.mongodb.net/devvault?retryWrites=true&w=majority
# DB_NAME=devvault
```

> **Note on MongoDB Connection**: If local MongoDB is not running and Atlas credentials are not set, DevVault will automatically use its in-memory Mock MongoDB (`mongomock`) so you can explore the application and test all features immediately!

### Step 5: Run the Application
```bash
python app.py
```
Open your browser and visit:
```
http://localhost:5000
```

---

## 7. Testing APIs with Postman

1. Open **Postman**.
2. Click **Import** in the top left.
3. Drag and drop the included file: `devvault_postman_collection.json`.
4. The collection will be imported with pre-configured requests organized into folders:
   - `Dashboard`
   - `Projects`
   - `Members`
   - `Tasks`
5. The `{{baseUrl}}` variable defaults to `http://localhost:5000`. Set `projectId`, `memberId`, and `taskId` in collection variables as you create entities.

---

## 8. Running Automated Tests

DevVault includes a comprehensive test suite covering all CRUD operations, input validations, error conditions, and aggregation queries:

```bash
pytest tests/ -v
```

Expected output:
```
devvault/tests/test_members.py::test_create_member_success PASSED
devvault/tests/test_members.py::test_create_member_invalid_email PASSED
devvault/tests/test_members.py::test_create_member_duplicate_email PASSED
devvault/tests/test_members.py::test_get_members_and_search PASSED
devvault/tests/test_members.py::test_update_member PASSED
devvault/tests/test_members.py::test_delete_member PASSED
devvault/tests/test_members.py::test_assign_project_to_member PASSED
devvault/tests/test_projects.py::test_create_project_success PASSED
devvault/tests/test_projects.py::test_create_project_missing_name PASSED
devvault/tests/test_projects.py::test_create_project_invalid_status PASSED
devvault/tests/test_projects.py::test_get_all_projects_and_pagination PASSED
devvault/tests/test_projects.py::test_search_projects_by_name PASSED
devvault/tests/test_projects.py::test_get_project_by_id_and_invalid_id PASSED
devvault/tests/test_projects.py::test_update_project PASSED
devvault/tests/test_projects.py::test_delete_project PASSED
devvault/tests/test_tasks.py::test_create_task_success PASSED
devvault/tests/test_tasks.py::test_create_task_missing_or_invalid_project PASSED
devvault/tests/test_tasks.py::test_create_task_invalid_status_and_priority PASSED
devvault/tests/test_tasks.py::test_filter_tasks PASSED
devvault/tests/test_tasks.py::test_update_and_delete_task PASSED
devvault/tests/test_tasks.py::test_dashboard_stats_endpoint PASSED

============================= 21 passed in 2.47s =============================
```

---

## 9. License & Contribution

DevVault is open-source and free to use for educational, demonstration, and production purposes.
Developed as a portfolio-ready demonstration of Python, Flask, and MongoDB engineering principles.
