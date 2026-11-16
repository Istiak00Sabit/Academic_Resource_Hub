// static/js/upload.js
document.addEventListener("DOMContentLoaded", () => {
    const uploadForm = document.getElementById("uploadForm");

    if (uploadForm) {
        uploadForm.addEventListener("submit", async function (e) {
            e.preventDefault();

            const message = document.getElementById("message");
            const fileInput = document.getElementById("pdf") || document.getElementById("file");

            if (!fileInput || !fileInput.files[0]) {
                message.className = "alert alert-danger";
                message.innerHTML = "Please select a file to upload.";
                return;
            }

            const formData = new FormData();
            formData.append("file", fileInput.files[0]);
            formData.append("pdf", fileInput.files[0]); // fallback for backend check

            formData.append("level", document.getElementById("level") ? document.getElementById("level").value : "");
            formData.append("semester", document.getElementById("semester").value);
            formData.append("course_code", document.getElementById("course_code").value);
            formData.append("course_title", document.getElementById("course_title").value);
            formData.append("resource_type", document.getElementById("resource_type").value);
            formData.append("exam_type", document.getElementById("exam_type") ? document.getElementById("exam_type").value : "");
            formData.append("exam_year", document.getElementById("exam_year") ? document.getElementById("exam_year").value : "");
            formData.append("session", document.getElementById("session") ? document.getElementById("session").value : "");

            try {
                const response = await fetch("/api/upload-resource", {
                    method: "POST",
                    body: formData
                });

                const result = await response.json();

                if (result.success) {
                    message.className = "alert alert-success";
                    message.innerHTML = result.message;
                    uploadForm.reset();
                } else {
                    message.className = "alert alert-danger";
                    message.innerHTML = result.message || "Upload failed.";
                }
            } catch (err) {
                message.className = "alert alert-danger";
                message.innerHTML = "An unexpected error occurred during upload.";
            }
        });
    }
});