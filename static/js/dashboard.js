// DevVault Dashboard Overview Script
document.addEventListener("DOMContentLoaded", () => {
    loadDashboardStats();

    const refreshBtn = document.getElementById("refreshBtn");
    if (refreshBtn) {
        refreshBtn.addEventListener("click", () => {
            refreshBtn.disabled = true;
            refreshBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span> Refreshing...';
            loadDashboardStats().finally(() => {
                refreshBtn.disabled = false;
                refreshBtn.innerHTML = '<i class="bi bi-arrow-clockwise me-1"></i> Refresh Data';
            });
        });
    }
});

async function loadDashboardStats() {
    try {
        const response = await fetch("/api/dashboard/stats");
        const json = await response.json();

        if (!json.success) {
            console.error("Failed to load dashboard stats:", json.error);
            showError("Failed to fetch dashboard stats.");
            return;
        }

        const data = json.data;

        // Populate metric cards
        document.getElementById("statTotalProjects").textContent = data.projects.total ?? 0;
        document.getElementById("statActiveProjects").textContent = data.projects.active ?? 0;
        document.getElementById("statCompletedProjects").textContent = data.projects.completed ?? 0;

        document.getElementById("statTotalMembers").textContent = data.members.total ?? 0;

        document.getElementById("statTotalTasks").textContent = data.tasks.total ?? 0;
        document.getElementById("statPendingTasks").textContent = data.tasks.pending ?? 0;
        document.getElementById("statCompletedTasks").textContent = data.tasks.completed ?? 0;

        // Populate Aggregation Table
        renderProjectStatsTable(data.project_task_breakdown || []);
    } catch (err) {
        console.error("Network error loading dashboard:", err);
        showError("Could not connect to the API server.");
    }
}

function renderProjectStatsTable(breakdown) {
    const tbody = document.getElementById("projectStatsTableBody");
    if (!tbody) return;

    if (breakdown.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="7" class="text-center py-4 text-muted">
                    <i class="bi bi-inbox fs-3 d-block mb-2"></i>
                    No projects found. <a href="/projects">Create your first project</a> to begin tracking!
                </td>
            </tr>
        `;
        return;
    }

    tbody.innerHTML = breakdown.map(p => {
        let badgeClass = "badge-planning";
        if (p.status === "In Progress") badgeClass = "badge-progress";
        if (p.status === "Completed") badgeClass = "badge-completed";

        return `
            <tr>
                <td class="fw-semibold text-dark">
                    <i class="bi bi-folder2 text-primary me-2"></i>${escapeHtml(p.project_name)}
                </td>
                <td>
                    <span class="badge-status ${badgeClass}">${p.status}</span>
                </td>
                <td class="text-center fw-bold">${p.total_tasks}</td>
                <td class="text-center text-success fw-semibold">${p.completed_tasks}</td>
                <td class="text-center text-warning fw-semibold">${p.pending_tasks}</td>
                <td>
                    <div class="d-flex align-items-center gap-2">
                        <div class="progress flex-grow-1">
                            <div class="progress-bar bg-success" role="progressbar" style="width: ${p.completion_percentage}%" aria-valuenow="${p.completion_percentage}" aria-valuemin="0" aria-valuemax="100"></div>
                        </div>
                        <span class="small fw-semibold text-muted" style="min-width: 45px;">${p.completion_percentage}%</span>
                    </div>
                </td>
                <td class="text-end">
                    <a href="/tasks?project_id=${p.project_id}" class="btn btn-sm btn-outline-secondary btn-action" title="View Project Tasks">
                        <i class="bi bi-list-task"></i> Tasks
                    </a>
                </td>
            </tr>
        `;
    }).join("");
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

function showError(msg) {
    const tbody = document.getElementById("projectStatsTableBody");
    if (tbody) {
        tbody.innerHTML = `<tr><td colspan="7" class="text-center text-danger py-4">${msg}</td></tr>`;
    }
}
