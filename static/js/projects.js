// DevVault Projects Client Script
let currentPage = 1;
const pageLimit = 10;
let projectModalInstance = null;
let viewModalInstance = null;

document.addEventListener("DOMContentLoaded", () => {
    projectModalInstance = new bootstrap.Modal(document.getElementById("projectModal"));
    viewModalInstance = new bootstrap.Modal(document.getElementById("viewProjectModal"));

    loadProjects();

    // Search and filter listeners
    document.getElementById("filterBtn").addEventListener("click", () => {
        currentPage = 1;
        loadProjects();
    });

    document.getElementById("resetFilterBtn").addEventListener("click", () => {
        document.getElementById("searchInput").value = "";
        document.getElementById("statusFilter").value = "";
        currentPage = 1;
        loadProjects();
    });

    document.getElementById("searchInput").addEventListener("keyup", (e) => {
        if (e.key === "Enter") {
            currentPage = 1;
            loadProjects();
        }
    });

    // Project Form Submit (Create or Update)
    document.getElementById("projectForm").addEventListener("submit", handleSaveProject);
});

async function loadProjects() {
    const tbody = document.getElementById("projectsTableBody");
    tbody.innerHTML = `
        <tr>
            <td colspan="6" class="text-center py-4 text-muted">
                <div class="spinner-border spinner-border-sm text-primary me-2"></div>
                Loading projects...
            </td>
        </tr>
    `;

    const search = document.getElementById("searchInput").value.trim();
    const status = document.getElementById("statusFilter").value;

    const params = new URLSearchParams({
        page: currentPage,
        limit: pageLimit,
    });
    if (search) params.append("search", search);
    if (status) params.append("status", status);

    try {
        const res = await fetch(`/api/projects?${params.toString()}`);
        const json = await res.json();

        if (!json.success) {
            tbody.innerHTML = `<tr><td colspan="6" class="text-center text-danger py-4">${json.error || "Failed to load projects."}</td></tr>`;
            return;
        }

        renderProjectsTable(json.data || []);
        renderPagination(json.pagination);
    } catch (err) {
        console.error("Error loading projects:", err);
        tbody.innerHTML = `<tr><td colspan="6" class="text-center text-danger py-4">Network error connecting to API.</td></tr>`;
    }
}

function renderProjectsTable(projects) {
    const tbody = document.getElementById("projectsTableBody");
    if (!projects || projects.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="6" class="text-center py-4 text-muted">
                    <i class="bi bi-inbox fs-3 d-block mb-2"></i>
                    No projects found matching the criteria.
                </td>
            </tr>
        `;
        return;
    }

    tbody.innerHTML = projects.map(p => {
        let badgeClass = "badge-planning";
        if (p.status === "In Progress") badgeClass = "badge-progress";
        if (p.status === "Completed") badgeClass = "badge-completed";

        const techPills = (p.technology_stack || []).map(t => `<span class="tag-pill">${escapeHtml(t)}</span>`).join("");

        const timeline = (p.start_date || p.deadline)
            ? `<div class="small text-muted">${p.start_date || "—"} &rarr; ${p.deadline || "—"}</div>`
            : `<span class="text-muted small">Not set</span>`;

        return `
            <tr>
                <td class="fw-semibold">
                    <a href="javascript:void(0)" onclick="viewProject('${p.project_id}')" class="text-decoration-none text-dark">
                        <i class="bi bi-folder2 text-primary me-1"></i>${escapeHtml(p.project_name)}
                    </a>
                </td>
                <td class="small text-muted" style="max-width: 250px;">
                    ${p.description ? escapeHtml(p.description.slice(0, 75)) + (p.description.length > 75 ? "..." : "") : "—"}
                </td>
                <td style="max-width: 200px;">
                    ${techPills || '<span class="text-muted small">—</span>'}
                </td>
                <td>
                    <span class="badge-status ${badgeClass}">${p.status}</span>
                </td>
                <td>${timeline}</td>
                <td class="text-end text-nowrap">
                    <button class="btn btn-sm btn-outline-info btn-action me-1" onclick="viewProject('${p.project_id}')" title="View Details">
                        <i class="bi bi-eye"></i>
                    </button>
                    <button class="btn btn-sm btn-outline-primary btn-action me-1" onclick="editProject('${p.project_id}')" title="Edit Project">
                        <i class="bi bi-pencil"></i>
                    </button>
                    <button class="btn btn-sm btn-outline-danger btn-action" onclick="deleteProject('${p.project_id}', '${escapeHtml(p.project_name)}')" title="Delete Project">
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
    info.textContent = `Showing ${start}-${end} of ${total} projects`;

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
    loadProjects();
}

function prepareCreateProject() {
    document.getElementById("projectForm").reset();
    document.getElementById("projectId").value = "";
    document.getElementById("projectModalTitle").textContent = "Create New Project";
}

async function editProject(id) {
    try {
        const res = await fetch(`/api/projects/${id}`);
        const json = await res.json();
        if (!json.success) {
            showToast(json.error || "Failed to load project details", "danger");
            return;
        }

        const p = json.data;
        document.getElementById("projectId").value = p.project_id;
        document.getElementById("projectName").value = p.project_name || "";
        document.getElementById("projectDescription").value = p.description || "";
        document.getElementById("projectTechStack").value = (p.technology_stack || []).join(", ");
        document.getElementById("projectStatus").value = p.status || "Planning";
        document.getElementById("projectStartDate").value = p.start_date || "";
        document.getElementById("projectDeadline").value = p.deadline || "";

        document.getElementById("projectModalTitle").textContent = "Edit Project";
        projectModalInstance.show();
    } catch (err) {
        showToast("Network error fetching project details", "danger");
    }
}

async function handleSaveProject(e) {
    e.preventDefault();
    const saveBtn = document.getElementById("saveProjectBtn");
    saveBtn.disabled = true;

    const projectId = document.getElementById("projectId").value;
    const isEdit = Boolean(projectId);

    const payload = {
        project_name: document.getElementById("projectName").value.trim(),
        description: document.getElementById("projectDescription").value.trim(),
        technology_stack: document.getElementById("projectTechStack").value,
        status: document.getElementById("projectStatus").value,
        start_date: document.getElementById("projectStartDate").value || null,
        deadline: document.getElementById("projectDeadline").value || null,
    };

    const url = isEdit ? `/api/projects/${projectId}` : "/api/projects";
    const method = isEdit ? "PUT" : "POST";

    try {
        const res = await fetch(url, {
            method,
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });
        const json = await res.json();

        if (json.success) {
            projectModalInstance.hide();
            showToast(json.message || "Project saved successfully!", "success");
            loadProjects();
        } else {
            showToast(json.error || "Failed to save project.", "danger");
        }
    } catch (err) {
        showToast("Error connecting to server.", "danger");
    } finally {
        saveBtn.disabled = false;
    }
}

async function viewProject(id) {
    try {
        const res = await fetch(`/api/projects/${id}`);
        const json = await res.json();
        if (!json.success) {
            showToast(json.error || "Failed to load project details", "danger");
            return;
        }

        const p = json.data;
        const body = document.getElementById("viewProjectBody");
        const techPills = (p.technology_stack || []).map(t => `<span class="tag-pill">${escapeHtml(t)}</span>`).join("");

        body.innerHTML = `
            <div class="mb-3">
                <h5 class="fw-bold mb-1">${escapeHtml(p.project_name)}</h5>
                <span class="badge-status ${p.status === "In Progress" ? "badge-progress" : (p.status === "Completed" ? "badge-completed" : "badge-planning")}">${p.status}</span>
            </div>
            <div class="mb-3">
                <label class="text-muted small fw-bold">Description</label>
                <p class="mb-0 text-dark">${p.description ? escapeHtml(p.description) : '<span class="text-muted">No description provided.</span>'}</p>
            </div>
            <div class="mb-3">
                <label class="text-muted small fw-bold">Technology Stack</label>
                <div>${techPills || '<span class="text-muted">None specified.</span>'}</div>
            </div>
            <div class="row g-2 mb-3">
                <div class="col-6">
                    <label class="text-muted small fw-bold">Start Date</label>
                    <div>${p.start_date || '—'}</div>
                </div>
                <div class="col-6">
                    <label class="text-muted small fw-bold">Deadline</label>
                    <div>${p.deadline || '—'}</div>
                </div>
            </div>
            <div class="small text-muted border-top pt-2">
                Project ID: <code>${p.project_id}</code><br>
                Created: ${p.created_at ? new Date(p.created_at).toLocaleString() : '—'}
            </div>
        `;
        viewModalInstance.show();
    } catch (err) {
        showToast("Network error fetching project details", "danger");
    }
}

async function deleteProject(id, name) {
    if (!confirm(`Are you sure you want to delete project "${name}"?\nAssociated tasks will also be removed.`)) {
        return;
    }

    try {
        const res = await fetch(`/api/projects/${id}`, { method: "DELETE" });
        const json = await res.json();
        if (json.success) {
            showToast("Project deleted successfully.", "success");
            loadProjects();
        } else {
            showToast(json.error || "Failed to delete project.", "danger");
        }
    } catch (err) {
        showToast("Network error deleting project.", "danger");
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
