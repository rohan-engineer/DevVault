// DevVault Members Client Script
let currentPage = 1;
const pageLimit = 10;
let memberModalInstance = null;
let viewModalInstance = null;
let allProjectsCache = [];

document.addEventListener("DOMContentLoaded", () => {
    memberModalInstance = new bootstrap.Modal(document.getElementById("memberModal"));
    viewModalInstance = new bootstrap.Modal(document.getElementById("viewMemberModal"));

    fetchProjectsCache();
    loadMembers();

    // Search listeners
    document.getElementById("searchBtn").addEventListener("click", () => {
        currentPage = 1;
        loadMembers();
    });

    document.getElementById("resetSearchBtn").addEventListener("click", () => {
        document.getElementById("searchInput").value = "";
        currentPage = 1;
        loadMembers();
    });

    document.getElementById("searchInput").addEventListener("keyup", (e) => {
        if (e.key === "Enter") {
            currentPage = 1;
            loadMembers();
        }
    });

    // Form submission
    document.getElementById("memberForm").addEventListener("submit", handleSaveMember);
});

async function fetchProjectsCache() {
    try {
        const res = await fetch("/api/projects?limit=100");
        const json = await res.json();
        if (json.success) {
            allProjectsCache = json.data || [];
        }
    } catch (e) {
        console.error("Failed to cache projects:", e);
    }
}

async function loadMembers() {
    const tbody = document.getElementById("membersTableBody");
    tbody.innerHTML = `
        <tr>
            <td colspan="6" class="text-center py-4 text-muted">
                <div class="spinner-border spinner-border-sm text-primary me-2"></div>
                Loading team members...
            </td>
        </tr>
    `;

    const search = document.getElementById("searchInput").value.trim();
    const params = new URLSearchParams({
        page: currentPage,
        limit: pageLimit,
    });
    if (search) params.append("search", search);

    try {
        const res = await fetch(`/api/members?${params.toString()}`);
        const json = await res.json();

        if (!json.success) {
            tbody.innerHTML = `<tr><td colspan="6" class="text-center text-danger py-4">${json.error || "Failed to load team members."}</td></tr>`;
            return;
        }

        renderMembersTable(json.data || []);
        renderPagination(json.pagination);
    } catch (err) {
        console.error("Error loading members:", err);
        tbody.innerHTML = `<tr><td colspan="6" class="text-center text-danger py-4">Network error connecting to API.</td></tr>`;
    }
}

function renderMembersTable(members) {
    const tbody = document.getElementById("membersTableBody");
    if (!members || members.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="6" class="text-center py-4 text-muted">
                    <i class="bi bi-people fs-3 d-block mb-2"></i>
                    No team members found.
                </td>
            </tr>
        `;
        return;
    }

    tbody.innerHTML = members.map(m => {
        const skillsPills = (m.skills || []).map(s => `<span class="tag-pill">${escapeHtml(s)}</span>`).join("");

        // Map assigned project IDs to names using cache if possible
        const projectBadges = (m.assigned_projects || []).map(pid => {
            const found = allProjectsCache.find(p => p.project_id === pid);
            const name = found ? found.project_name : `Project #${pid.slice(-4)}`;
            return `<span class="badge bg-light text-dark border me-1 mb-1"><i class="bi bi-folder2 text-primary me-1"></i>${escapeHtml(name)}</span>`;
        }).join("");

        return `
            <tr>
                <td>
                    <div class="d-flex align-items-center">
                        <div class="rounded-circle bg-primary bg-opacity-10 text-primary d-flex align-items-center justify-content-center me-2 fw-bold" style="width: 36px; height: 36px; min-width: 36px;">
                            ${m.name ? m.name.charAt(0).toUpperCase() : "U"}
                        </div>
                        <div>
                            <div class="fw-semibold text-dark">${escapeHtml(m.name)}</div>
                            <div class="small text-muted">${escapeHtml(m.email)}</div>
                        </div>
                    </div>
                </td>
                <td>
                    <span class="badge bg-secondary bg-opacity-10 text-secondary border">${escapeHtml(m.role || "Developer")}</span>
                </td>
                <td style="max-width: 220px;">
                    ${skillsPills || '<span class="text-muted small">—</span>'}
                </td>
                <td style="max-width: 240px;">
                    ${projectBadges || '<span class="text-muted small">None assigned</span>'}
                </td>
                <td class="small text-muted">
                    ${m.created_at ? new Date(m.created_at).toLocaleDateString() : '—'}
                </td>
                <td class="text-end text-nowrap">
                    <button class="btn btn-sm btn-outline-info btn-action me-1" onclick="viewMember('${m.member_id}')" title="View Details">
                        <i class="bi bi-eye"></i>
                    </button>
                    <button class="btn btn-sm btn-outline-primary btn-action me-1" onclick="editMember('${m.member_id}')" title="Edit Member">
                        <i class="bi bi-pencil"></i>
                    </button>
                    <button class="btn btn-sm btn-outline-danger btn-action" onclick="deleteMember('${m.member_id}', '${escapeHtml(m.name)}')" title="Delete Member">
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
    info.textContent = `Showing ${start}-${end} of ${total} members`;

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
    loadMembers();
}

function renderProjectCheckboxes(selectedIds = []) {
    const container = document.getElementById("projectCheckboxes");
    if (!allProjectsCache || allProjectsCache.length === 0) {
        container.innerHTML = '<span class="text-muted small">No projects created yet. Create a project first.</span>';
        return;
    }

    container.innerHTML = allProjectsCache.map(p => {
        const isChecked = selectedIds.includes(p.project_id) ? "checked" : "";
        return `
            <div class="form-check">
                <input class="form-check-input project-assign-check" type="checkbox" value="${p.project_id}" id="chk_${p.project_id}" ${isChecked}>
                <label class="form-check-label small" for="chk_${p.project_id}">
                    ${escapeHtml(p.project_name)} <span class="text-muted">(${p.status})</span>
                </label>
            </div>
        `;
    }).join("");
}

function prepareCreateMember() {
    document.getElementById("memberForm").reset();
    document.getElementById("memberId").value = "";
    document.getElementById("memberModalTitle").textContent = "Add Team Member";
    renderProjectCheckboxes([]);
}

async function editMember(id) {
    try {
        const res = await fetch(`/api/members/${id}`);
        const json = await res.json();
        if (!json.success) {
            showToast(json.error || "Failed to load member details", "danger");
            return;
        }

        const m = json.data;
        document.getElementById("memberId").value = m.member_id;
        document.getElementById("memberName").value = m.name || "";
        document.getElementById("memberEmail").value = m.email || "";
        document.getElementById("memberRole").value = m.role || "";
        document.getElementById("memberSkills").value = (m.skills || []).join(", ");

        renderProjectCheckboxes(m.assigned_projects || []);

        document.getElementById("memberModalTitle").textContent = "Edit Team Member";
        memberModalInstance.show();
    } catch (err) {
        showToast("Network error fetching member details", "danger");
    }
}

async function handleSaveMember(e) {
    e.preventDefault();
    const saveBtn = document.getElementById("saveMemberBtn");
    saveBtn.disabled = true;

    const memberId = document.getElementById("memberId").value;
    const isEdit = Boolean(memberId);

    // Get checked project IDs
    const checkedProjects = Array.from(document.querySelectorAll(".project-assign-check:checked")).map(el => el.value);

    const payload = {
        name: document.getElementById("memberName").value.trim(),
        email: document.getElementById("memberEmail").value.trim(),
        role: document.getElementById("memberRole").value.trim(),
        skills: document.getElementById("memberSkills").value,
        assigned_projects: checkedProjects,
    };

    const url = isEdit ? `/api/members/${memberId}` : "/api/members";
    const method = isEdit ? "PUT" : "POST";

    try {
        const res = await fetch(url, {
            method,
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });
        const json = await res.json();

        if (json.success) {
            memberModalInstance.hide();
            showToast(json.message || "Team member saved successfully!", "success");
            loadMembers();
        } else {
            showToast(json.error || "Failed to save member.", "danger");
        }
    } catch (err) {
        showToast("Error connecting to server.", "danger");
    } finally {
        saveBtn.disabled = false;
    }
}

async function viewMember(id) {
    try {
        const res = await fetch(`/api/members/${id}`);
        const json = await res.json();
        if (!json.success) {
            showToast(json.error || "Failed to load member details", "danger");
            return;
        }

        const m = json.data;
        const body = document.getElementById("viewMemberBody");
        const skillsPills = (m.skills || []).map(s => `<span class="tag-pill">${escapeHtml(s)}</span>`).join("");

        const projectBadges = (m.assigned_projects || []).map(pid => {
            const found = allProjectsCache.find(p => p.project_id === pid);
            const name = found ? found.project_name : pid;
            return `<li class="list-group-item py-1 px-2 small"><i class="bi bi-folder2 text-primary me-2"></i>${escapeHtml(name)}</li>`;
        }).join("");

        body.innerHTML = `
            <div class="d-flex align-items-center mb-3">
                <div class="rounded-circle bg-primary bg-opacity-10 text-primary d-flex align-items-center justify-content-center me-3 fw-bold fs-4" style="width: 50px; height: 50px;">
                    ${m.name ? m.name.charAt(0).toUpperCase() : "U"}
                </div>
                <div>
                    <h5 class="fw-bold mb-0">${escapeHtml(m.name)}</h5>
                    <div class="text-muted small">${escapeHtml(m.email)}</div>
                    <span class="badge bg-secondary bg-opacity-10 text-secondary border mt-1">${escapeHtml(m.role || "Developer")}</span>
                </div>
            </div>
            <div class="mb-3">
                <label class="text-muted small fw-bold">Skills</label>
                <div>${skillsPills || '<span class="text-muted">No skills listed.</span>'}</div>
            </div>
            <div class="mb-3">
                <label class="text-muted small fw-bold">Assigned Projects</label>
                <ul class="list-group list-group-flush border rounded mt-1">
                    ${projectBadges || '<li class="list-group-item text-muted small">No assigned projects.</li>'}
                </ul>
            </div>
            <div class="small text-muted border-top pt-2">
                Member ID: <code>${m.member_id}</code><br>
                Member Since: ${m.created_at ? new Date(m.created_at).toLocaleString() : '—'}
            </div>
        `;
        viewModalInstance.show();
    } catch (err) {
        showToast("Network error fetching member details", "danger");
    }
}

async function deleteMember(id, name) {
    if (!confirm(`Are you sure you want to delete member "${name}"?\nThey will be unassigned from any linked tasks.`)) {
        return;
    }

    try {
        const res = await fetch(`/api/members/${id}`, { method: "DELETE" });
        const json = await res.json();
        if (json.success) {
            showToast("Member deleted successfully.", "success");
            loadMembers();
        } else {
            showToast(json.error || "Failed to delete member.", "danger");
        }
    } catch (err) {
        showToast("Network error deleting member.", "danger");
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
