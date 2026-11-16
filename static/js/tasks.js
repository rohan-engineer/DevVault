// DevVault Tasks Client Script
let currentPage = 1;
const pageLimit = 10;
let taskModalInstance = null;
let viewModalInstance = null;
let projectsCache = [];
let membersCache = [];

document.addEventListener("DOMContentLoaded", async () => {
    taskModalInstance = new bootstrap.Modal(document.getElementById("taskModal"));
    viewModalInstance = new bootstrap.Modal(document.getElementById("viewTaskModal"));

    // Check URL parameters for pre-selected project filter (e.g. from Dashboard)
    const urlParams = new URLSearchParams(window.location.search);
    const preselectedProject = urlParams.get("project_id");

    await Promise.all([loadProjectsDropdown(), loadMembersDropdown()]);

    if (preselectedProject) {
        const pFilter = document.getElementById("projectFilter");
        if (pFilter) pFilter.value = preselectedProject;
    }

    loadTasks();

    // Filter listeners
    document.getElementById("filterBtn").addEventListener("click", () => {
        currentPage = 1;
        loadTasks();
    });

    document.getElementById("resetFilterBtn").addEventListener("click", () => {
        document.getElementById("searchInput").value = "";
        document.getElementById("projectFilter").value = "";
        document.getElementById("memberFilter").value = "";
        document.getElementById("statusFilter").value = "";
        document.getElementById("priorityFilter").value = "";
        currentPage = 1;
        loadTasks();
    });

    document.getElementById("searchInput").addEventListener("keyup", (e) => {
        if (e.key === "Enter") {
            currentPage = 1;
            loadTasks();
        }
    });

    // Form submit
    document.getElementById("taskForm").addEventListener("submit", handleSaveTask);
});

async function loadProjectsDropdown() {
    try {
        const res = await fetch("/api/projects?limit=100");
        const json = await res.json();
        if (json.success) {
            projectsCache = json.data || [];

            const pFilter = document.getElementById("projectFilter");
            const tProject = document.getElementById("taskProject");

            const filterOptions = projectsCache.map(p => `<option value="${p.project_id}">${escapeHtml(p.project_name)}</option>`).join("");
            pFilter.innerHTML = '<option value="">All Projects</option>' + filterOptions;
            tProject.innerHTML = '<option value="">Select Project</option>' + filterOptions;
        }
    } catch (e) {
        console.error("Failed to load projects for dropdown:", e);
    }
}

async function loadMembersDropdown() {
    try {
        const res = await fetch("/api/members?limit=100");
        const json = await res.json();
        if (json.success) {
            membersCache = json.data || [];

            const mFilter = document.getElementById("memberFilter");
            const tMember = document.getElementById("taskMember");

            const filterOptions = membersCache.map(m => `<option value="${m.member_id}">${escapeHtml(m.name)} (${escapeHtml(m.role || "Dev")})</option>`).join("");
            mFilter.innerHTML = '<option value="">All Members</option>' + filterOptions;
            tMember.innerHTML = '<option value="">Unassigned</option>' + filterOptions;
        }
    } catch (e) {
        console.error("Failed to load members for dropdown:", e);
    }
}

async function loadTasks() {
    const tbody = document.getElementById("tasksTableBody");
    tbody.innerHTML = `
        <tr>
            <td colspan="7" class="text-center py-4 text-muted">
                <div class="spinner-border spinner-border-sm text-primary me-2"></div>
                Loading tasks...
            </td>
        </tr>
    `;

    const search = document.getElementById("searchInput").value.trim();
    const projectId = document.getElementById("projectFilter").value;
    const memberId = document.getElementById("memberFilter").value;
    const status = document.getElementById("statusFilter").value;
    const priority = document.getElementById("priorityFilter").value;

    const params = new URLSearchParams({
        page: currentPage,
        limit: pageLimit,
    });
    if (search) params.append("search", search);
    if (projectId) params.append("project_id", projectId);
    if (memberId) params.append("member_id", memberId);
    if (status) params.append("status", status);
    if (priority) params.append("priority", priority);

    try {
        const res = await fetch(`/api/tasks?${params.toString()}`);
        const json = await res.json();

        if (!json.success) {
            tbody.innerHTML = `<tr><td colspan="7" class="text-center text-danger py-4">${json.error || "Failed to load tasks."}</td></tr>`;
            return;
        }

        renderTasksTable(json.data || []);
        renderPagination(json.pagination);
    } catch (err) {
        console.error("Error loading tasks:", err);
        tbody.innerHTML = `<tr><td colspan="7" class="text-center text-danger py-4">Network error connecting to API.</td></tr>`;
    }
}

function renderTasksTable(tasks) {
    const tbody = document.getElementById("tasksTableBody");
    if (!tasks || tasks.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="7" class="text-center py-4 text-muted">
                    <i class="bi bi-inbox fs-3 d-block mb-2"></i>
                    No tasks found matching the criteria.
                </td>
            </tr>
        `;
        return;
    }

    tbody.innerHTML = tasks.map(t => {
        let statusBadge = "badge-todo";
        if (t.status === "In Progress") statusBadge = "badge-progress";
        if (t.status === "Completed") statusBadge = "badge-completed";

        let priorityBadge = "badge-priority-medium";
        if (t.priority === "Low") priorityBadge = "badge-priority-low";
        if (t.priority === "High") priorityBadge = "badge-priority-high";

        return `
            <tr>
                <td class="fw-semibold">
                    <a href="javascript:void(0)" onclick="viewTask('${t.task_id}')" class="text-decoration-none text-dark">
                        ${t.status === "Completed" ? '<i class="bi bi-check-circle-fill text-success me-1"></i>' : '<i class="bi bi-circle text-muted me-1"></i>'}
                        <span class="${t.status === "Completed" ? "text-decoration-line-through text-muted" : ""}">${escapeHtml(t.title)}</span>
                    </a>
                </td>
                <td>
                    <span class="badge bg-light text-dark border">
                        <i class="bi bi-folder2 text-primary me-1"></i>${escapeHtml(t.project_name || "Unknown")}
                    </span>
                </td>
                <td class="small">
                    ${t.assigned_member_name !== "Unassigned" 
                        ? `<span class="badge bg-secondary bg-opacity-10 text-secondary border"><i class="bi bi-person me-1"></i>${escapeHtml(t.assigned_member_name)}</span>` 
                        : '<span class="text-muted small">Unassigned</span>'}
                </td>
                <td>
                    <span class="badge-status ${priorityBadge}">${t.priority}</span>
                </td>
                <td>
                    <!-- Quick status change dropdown -->
                    <div class="dropdown d-inline-block">
                        <button class="badge-status ${statusBadge} border-0 dropdown-toggle" type="button" data-bs-toggle="dropdown">
                            ${t.status}
                        </button>
                        <ul class="dropdown-menu shadow-sm">
                            <li><button class="dropdown-item small" onclick="quickUpdateStatus('${t.task_id}', 'To Do')">To Do</button></li>
                            <li><button class="dropdown-item small" onclick="quickUpdateStatus('${t.task_id}', 'In Progress')">In Progress</button></li>
                            <li><button class="dropdown-item small" onclick="quickUpdateStatus('${t.task_id}', 'Completed')">Completed</button></li>
                        </ul>
                    </div>
                </td>
                <td class="small text-muted">
                    ${t.due_date || "—"}
                </td>
                <td class="text-end text-nowrap">
                    <button class="btn btn-sm btn-outline-info btn-action me-1" onclick="viewTask('${t.task_id}')" title="View Task">
                        <i class="bi bi-eye"></i>
                    </button>
                    <button class="btn btn-sm btn-outline-primary btn-action me-1" onclick="editTask('${t.task_id}')" title="Edit Task">
                        <i class="bi bi-pencil"></i>
                    </button>
                    <button class="btn btn-sm btn-outline-danger btn-action" onclick="deleteTask('${t.task_id}', '${escapeHtml(t.title)}')" title="Delete Task">
                        <i class="bi bi-trash"></i>
                    </button>
                </td>
            </tr>
        `;
    }).join("");
}

function renderPagination(pagination) {
    const info = document.getElementById("paginationInfo");
    const list = document.getElementById("paginationList");

    if (!pagination) {
        info.textContent = "";
        list.innerHTML = "";
        return;
    }

    const { page, total, limit, total_pages } = pagination;
    const start = total === 0 ? 0 : (page - 1) * limit + 1;
    const end = Math.min(page * limit, total);
    info.textContent = `Showing ${start}-${end} of ${total} tasks`;

    let html = `
        <li class="page-item ${page <= 1 ? "disabled" : ""}">
            <button class="page-link" onclick="goToPage(${page - 1})">&laquo;</button>
        </li>
    `;

    for (let i = 1; i <= total_pages; i++) {
        html += `
            <li class="page-item ${i === page ? "active" : ""}">
                <button class="page-link" onclick="goToPage(${i})">${i}</button>
            </li>
        `;
    }

    html += `
        <li class="page-item ${page >= total_pages ? "disabled" : ""}">
            <button class="page-link" onclick="goToPage(${page + 1})">&raquo;</button>
        </li>
    `;

    list.innerHTML = html;
}

function goToPage(p) {
    currentPage = p;
    loadTasks();
}

function prepareCreateTask() {
    document.getElementById("taskForm").reset();
    document.getElementById("taskId").value = "";
    document.getElementById("taskModalTitle").textContent = "Create New Task";
    document.getElementById("taskPriority").value = "Medium";
    document.getElementById("taskStatus").value = "To Do";

    // If currently filtered by a project, pre-select that project in modal
    const currentProjectFilter = document.getElementById("projectFilter").value;
    if (currentProjectFilter) {
        document.getElementById("taskProject").value = currentProjectFilter;
    }
}

async function editTask(id) {
    try {
        const res = await fetch(`/api/tasks/${id}`);
        const json = await res.json();
        if (!json.success) {
            showToast(json.error || "Failed to load task details", "danger");
            return;
        }

        const t = json.data;
        document.getElementById("taskId").value = t.task_id;
        document.getElementById("taskTitle").value = t.title || "";
        document.getElementById("taskDescription").value = t.description || "";
        document.getElementById("taskProject").value = t.project_id || "";
        document.getElementById("taskMember").value = t.assigned_member_id || "";
        document.getElementById("taskPriority").value = t.priority || "Medium";
        document.getElementById("taskStatus").value = t.status || "To Do";
        document.getElementById("taskDueDate").value = t.due_date || "";

        document.getElementById("taskModalTitle").textContent = "Edit Task";
        taskModalInstance.show();
    } catch (err) {
        showToast("Network error fetching task details", "danger");
    }
}

async function quickUpdateStatus(taskId, newStatus) {
    try {
        const res = await fetch(`/api/tasks/${taskId}`, {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ status: newStatus }),
        });
        const json = await res.json();

        if (json.success) {
            showToast(`Task status updated to "${newStatus}"`, "success");
            loadTasks();
        } else {
            showToast(json.error || "Failed to update status", "danger");
        }
    } catch (err) {
        showToast("Error updating status.", "danger");
    }
}

async function handleSaveTask(e) {
    e.preventDefault();
    const saveBtn = document.getElementById("saveTaskBtn");
    saveBtn.disabled = true;

    const taskId = document.getElementById("taskId").value;
    const isEdit = Boolean(taskId);

    const payload = {
        title: document.getElementById("taskTitle").value.trim(),
        description: document.getElementById("taskDescription").value.trim(),
        project_id: document.getElementById("taskProject").value,
        assigned_member_id: document.getElementById("taskMember").value || null,
        priority: document.getElementById("taskPriority").value,
        status: document.getElementById("taskStatus").value,
        due_date: document.getElementById("taskDueDate").value || null,
    };

    const url = isEdit ? `/api/tasks/${taskId}` : "/api/tasks";
    const method = isEdit ? "PUT" : "POST";

    try {
        const res = await fetch(url, {
            method,
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });
        const json = await res.json();

        if (json.success) {
            taskModalInstance.hide();
            showToast(json.message || "Task saved successfully!", "success");
            loadTasks();
        } else {
            showToast(json.error || "Failed to save task.", "danger");
        }
    } catch (err) {
        showToast("Error connecting to server.", "danger");
    } finally {
        saveBtn.disabled = false;
    }
}

async function viewTask(id) {
    try {
        const res = await fetch(`/api/tasks/${id}`);
        const json = await res.json();
        if (!json.success) {
            showToast(json.error || "Failed to load task details", "danger");
            return;
        }

        const t = json.data;
        const body = document.getElementById("viewTaskBody");

        let statusBadge = "badge-todo";
        if (t.status === "In Progress") statusBadge = "badge-progress";
        if (t.status === "Completed") statusBadge = "badge-completed";

        let priorityBadge = "badge-priority-medium";
        if (t.priority === "Low") priorityBadge = "badge-priority-low";
        if (t.priority === "High") priorityBadge = "badge-priority-high";

        body.innerHTML = `
            <div class="mb-3">
                <h5 class="fw-bold mb-2">${escapeHtml(t.title)}</h5>
                <div class="d-flex gap-2">
                    <span class="badge-status ${statusBadge}">${t.status}</span>
                    <span class="badge-status ${priorityBadge}">Priority: ${t.priority}</span>
                </div>
            </div>
            <div class="mb-3">
                <label class="text-muted small fw-bold">Description</label>
                <p class="mb-0 text-dark">${t.description ? escapeHtml(t.description) : '<span class="text-muted">No description provided.</span>'}</p>
            </div>
            <div class="row g-2 mb-3">
                <div class="col-6">
                    <label class="text-muted small fw-bold">Project</label>
                    <div><i class="bi bi-folder2 text-primary me-1"></i>${escapeHtml(t.project_name || "Unknown")}</div>
                </div>
                <div class="col-6">
                    <label class="text-muted small fw-bold">Assigned Member</label>
                    <div><i class="bi bi-person text-secondary me-1"></i>${escapeHtml(t.assigned_member_name || "Unassigned")}</div>
                </div>
            </div>
            <div class="mb-3">
                <label class="text-muted small fw-bold">Due Date</label>
                <div>${t.due_date || '—'}</div>
            </div>
            <div class="small text-muted border-top pt-2">
                Task ID: <code>${t.task_id}</code><br>
                Created: ${t.created_at ? new Date(t.created_at).toLocaleString() : '—'}
            </div>
        `;
        viewModalInstance.show();
    } catch (err) {
        showToast("Network error fetching task details", "danger");
    }
}

async function deleteTask(id, title) {
    if (!confirm(`Are you sure you want to delete task "${title}"?`)) {
        return;
    }

    try {
        const res = await fetch(`/api/tasks/${id}`, { method: "DELETE" });
        const json = await res.json();
        if (json.success) {
            showToast("Task deleted successfully.", "success");
            loadTasks();
        } else {
            showToast(json.error || "Failed to delete task.", "danger");
        }
    } catch (err) {
        showToast("Network error deleting task.", "danger");
    }
}

function showToast(message, type = "info") {
    const container = document.getElementById("toastContainer");
    const toast = document.createElement("div");
    toast.className = `toast align-items-center text-white bg-${type === "danger" ? "danger" : (type === "success" ? "success" : "primary")} border-0 show mb-2`;
    toast.setAttribute("role", "alert");
    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">${escapeHtml(message)}</div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
    `;
    container.appendChild(toast);
    setTimeout(() => {
        toast.remove();
    }, 4000);
}

function escapeHtml(str) {
    if (!str) return "";
    return str.replace(/[&<>'"]/g, tag => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        "'": "&#39;",
        '"': "&quot;"
    }[tag] || tag));
}
