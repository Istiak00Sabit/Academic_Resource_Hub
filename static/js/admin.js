// static/js/admin.js
document.addEventListener("DOMContentLoaded", loadAdminData);

async function loadAdminData() {
    // 1. Get the correct tbody ID matching admin_dashboard.html
    const tableBody = document.getElementById("pendingTable");
    if (!tableBody) return;

    try {
        const response = await fetch("/api/pending-users");

        if (response.status === 403) {
            tableBody.innerHTML = `<tr><td colspan="7" class="text-center text-danger py-4">Unauthorized access. Log in as Super Admin.</td></tr>`;
            return;
        }

        const data = await response.json();

        // 2. Update Statistics Counters matching admin_dashboard.html IDs
        if (document.getElementById("totalUsers")) document.getElementById("totalUsers").innerText = data.total_users || 0;
        if (document.getElementById("studentCount")) document.getElementById("studentCount").innerText = data.students || 0;
        if (document.getElementById("teacherCount")) document.getElementById("teacherCount").innerText = data.teachers || 0;
        if (document.getElementById("crCount")) document.getElementById("crCount").innerText = data.crs || 0;
        if (document.getElementById("resourceCount")) document.getElementById("resourceCount").innerText = data.resources || 0;
        if (document.getElementById("pendingUsers")) document.getElementById("pendingUsers").innerText = data.pending_users || 0;

        // 3. Extract pending users array safely
        const pendingUsers = data.users || [];

        if (pendingUsers.length === 0) {
            tableBody.innerHTML = `<tr><td colspan="7" class="text-center py-4 text-muted">No pending registration requests.</td></tr>`;
            return;
        }

        // 4. Render Table Rows (7 columns matching the <th> structure in template)
        tableBody.innerHTML = pendingUsers.map(user => `
            <tr>
                <td><strong>${user.user_id}</strong></td>
                <td>${user.name}</td>
                <td>${user.email}</td>
                <td>${user.department}</td>
                <td><span class="badge bg-primary">${user.role}</span></td>
                <td><span class="badge bg-warning text-dark">Pending</span></td>
                <td>
                    <button class="btn btn-sm btn-success me-1" onclick="approveUser('${user.user_id}')">Approve</button>
                    <button class="btn btn-sm btn-danger" onclick="rejectUser('${user.user_id}')">Reject</button>
                </td>
            </tr>
        `).join("");

    } catch (err) {
        console.error("Failed to load admin data:", err);
        tableBody.innerHTML = `<tr><td colspan="7" class="text-center text-danger py-4">Error loading requests. Check console.</td></tr>`;
    }
}

async function approveUser(userId) {
    try {
        const response = await fetch("/api/approve-user", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ user_id: userId })
        });
        const res = await response.json();
        if (res.success) {
            loadAdminData();
        } else {
            alert(res.message || "Failed to approve user.");
        }
    } catch (err) {
        alert("Error connecting to server.");
    }
}

async function rejectUser(userId) {
    if (!confirm(`Are you sure you want to reject and remove user ${userId}?`)) return;

    try {
        const response = await fetch("/api/reject-user", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ user_id: userId })
        });
        const res = await response.json();
        if (res.success) {
            loadAdminData();
        } else {
            alert(res.message || "Failed to reject user.");
        }
    } catch (err) {
        alert("Error connecting to server.");
    }
}