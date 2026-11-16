// static/js/search.js
document.addEventListener("DOMContentLoaded", () => {
    const searchForm = document.getElementById("searchForm");

    if (searchForm) {
        searchForm.addEventListener("submit", async function (e) {
            e.preventDefault();
            performSearch();
        });
    }
});

async function performSearch() {
    const tableBody = document.getElementById("searchResultsBody");
    if (!tableBody) return;

    tableBody.innerHTML = `<tr><td colspan="7" class="text-center py-4">Searching...</td></tr>`;

    const payload = {
        level: document.getElementById("level") ? document.getElementById("level").value : "",
        semester: document.getElementById("semester") ? document.getElementById("semester").value : "",
        course_code: document.getElementById("course_code") ? document.getElementById("course_code").value : "",
        course_title: document.getElementById("course_title") ? document.getElementById("course_title").value : "",
        resource_type: document.getElementById("resource_type") ? document.getElementById("resource_type").value : "",
        exam_type: document.getElementById("exam_type") ? document.getElementById("exam_type").value : ""
    };

    try {
        const response = await fetch("/api/search", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (data.length === 0) {
            tableBody.innerHTML = `<tr><td colspan="7" class="text-center py-4 text-warning">No matching resources found.</td></tr>`;
            return;
        }

        tableBody.innerHTML = data.map(res => `
            <tr>
                <td><strong>${res.course_code}</strong></td>
                <td>${res.course_title}</td>
                <td>${res.semester} (${res.level})</td>
                <td><span class="badge bg-secondary">${res.resource_type}</span></td>
                <td>${res.exam_type} ${res.exam_year ? `(${res.exam_year})` : ''}</td>
                <td>${res.uploaded_by_name}</td>
                <td>
                    <a href="/uploads/${res.file_url}" class="btn btn-sm btn-outline-primary" download target="_blank">
                        Download
                    </a>
                </td>
            </tr>
        `).join("");
    } catch (err) {
        tableBody.innerHTML = `<tr><td colspan="7" class="text-center text-danger py-4">Error fetching search results.</td></tr>`;
    }
}