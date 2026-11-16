// static/js/resources.html.js
document.addEventListener("DOMContentLoaded", fetchResources);

async function fetchResources() {
    const tableBody = document.getElementById("resourcesTableBody");
    if (!tableBody) return;

    try {
        const response = await fetch("/api/resources");
        const data = await response.json();

        if (data.length === 0) {
            tableBody.innerHTML = `<tr><td colspan="8" class="text-center py-4">No resources found.</td></tr>`;
            return;
        }

        tableBody.innerHTML = data.map(res => `
            <tr>
                <td><strong>${res.course_code}</strong></td>
                <td>${res.course_title}</td>
                <td>${res.semester} (${res.level})</td>
                <td><span class="badge bg-info text-dark">${res.resource_type}</span></td>
                <td>${res.uploaded_by_name}</td>
                <td>${res.upload_date}</td>
                <td>
                    <a href="/uploads/${res.file_url}" class="btn btn-sm btn-outline-primary" download target="_blank">
                        Download
                    </a>
                </td>
                ${res.action ? `<td>${res.action}</td>` : ""}
            </tr>
        `).join("");
    } catch (err) {
        tableBody.innerHTML = `<tr><td colspan="8" class="text-center text-danger py-4">Failed to load resources.</td></tr>`;
    }
}

async function deleteResource(id) {
    if (!confirm("Are you sure you want to delete this resource?")) return;

    try {
        const response = await fetch(`/api/delete-resource/${id}`, { method: "DELETE" });
        const res = await response.json();

        if (res.success) {
            fetchResources();
        } else {
            alert("Failed to delete resource.");
        }
    } catch (err) {
        alert("Error deleting resource.");
    }
}